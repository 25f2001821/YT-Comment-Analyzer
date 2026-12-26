import json
import logging
import os
import pickle

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import mlflow
import mlflow.sklearn
import pandas as pd
import seaborn as sns
import yaml
from dotenv import load_dotenv
from mlflow.models import infer_signature
from sklearn.metrics import classification_report, confusion_matrix

# logging configuration
logger = logging.getLogger('model_evaluation')
logger.setLevel('DEBUG')

console_handler = logging.StreamHandler()
console_handler.setLevel('DEBUG')

file_handler = logging.FileHandler('model_evaluation_errors.log')
file_handler.setLevel('ERROR')

formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
console_handler.setFormatter(formatter)
file_handler.setFormatter(formatter)

logger.addHandler(console_handler)
logger.addHandler(file_handler)


def load_data(file_path: str) -> pd.DataFrame:
    """Load data from a CSV file."""
    try:
        df = pd.read_csv(file_path)
        df.fillna('', inplace=True)
        logger.debug('Data loaded and NaNs filled from %s', file_path)
        return df
    except Exception as e:
        logger.error('Error loading data from %s: %s', file_path, e)
        raise


def load_pickle(file_path: str):
    """Load a pickled model or vectorizer."""
    try:
        with open(file_path, 'rb') as file:
            obj = pickle.load(file)
        logger.debug('Loaded %s', file_path)
        return obj
    except Exception as e:
        logger.error('Error loading %s: %s', file_path, e)
        raise


def load_params(params_path: str) -> dict:
    """Load parameters from a YAML file."""
    try:
        with open(params_path, 'r') as file:
            params = yaml.safe_load(file)
        logger.debug('Parameters loaded from %s', params_path)
        return params
    except Exception as e:
        logger.error('Error loading parameters from %s: %s', params_path, e)
        raise


def save_json(data: dict, file_path: str) -> None:
    """Save a dictionary as a JSON file."""
    try:
        with open(file_path, 'w') as file:
            json.dump(data, file, indent=4)
        logger.debug('Saved %s', file_path)
    except Exception as e:
        logger.error('Error saving %s: %s', file_path, e)
        raise


def save_confusion_matrix(cm, labels, file_path: str) -> None:
    """Save the confusion matrix as an image."""
    try:
        plt.figure(figsize=(8, 6))
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
                    xticklabels=labels, yticklabels=labels)
        plt.title('Confusion Matrix for Test Data')
        plt.xlabel('Predicted')
        plt.ylabel('Actual')
        plt.savefig(file_path)
        plt.close()
        logger.debug('Confusion matrix saved to %s', file_path)
    except Exception as e:
        logger.error('Error saving confusion matrix to %s: %s', file_path, e)
        raise


def main():
    try:
        root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../'))
        load_dotenv(os.path.join(root_dir, '.env'))

        mlflow.set_tracking_uri(os.getenv('MLFLOW_TRACKING_URI', 'sqlite:///mlflow.db'))
        mlflow.set_experiment('dvc-pipeline-runs')

        params = load_params(os.path.join(root_dir, 'params.yaml'))
        model = load_pickle(os.path.join(root_dir, 'lgbm_model.pkl'))
        vectorizer_path = os.path.join(root_dir, 'tfidf_vectorizer.pkl')
        vectorizer = load_pickle(vectorizer_path)
        test_data = load_data(os.path.join(root_dir, 'data/interim/test_processed.csv'))

        X_test = vectorizer.transform(test_data['clean_comment'].values)
        y_test = test_data['category'].values

        with mlflow.start_run() as run:
            # Parameters
            for section in params.values():
                mlflow.log_params(section)

            # Metrics
            y_pred = model.predict(X_test)
            report = classification_report(y_test, y_pred, output_dict=True)
            save_json(report, os.path.join(root_dir, 'metrics.json'))

            mlflow.log_metric('accuracy', report['accuracy'])
            for label, values in report.items():
                if isinstance(values, dict):
                    mlflow.log_metrics({
                        f'test_{label}_precision': values['precision'],
                        f'test_{label}_recall': values['recall'],
                        f'test_{label}_f1-score': values['f1-score'],
                    })

            # Confusion matrix
            cm_path = os.path.join(root_dir, 'confusion_matrix.png')
            cm = confusion_matrix(y_test, y_pred, labels=model.classes_)
            save_confusion_matrix(cm, model.classes_, cm_path)
            mlflow.log_artifact(cm_path)

            # Model and vectorizer
            input_example = pd.DataFrame(
                X_test[:5].toarray(), columns=vectorizer.get_feature_names_out()
            )
            signature = infer_signature(input_example, model.predict(X_test[:5]))
            model_info = mlflow.sklearn.log_model(
                model,
                name='lgbm_model',
                signature=signature,
                input_example=input_example,
                skops_trusted_types=[
                    'collections.OrderedDict',
                    'lightgbm.basic.Booster',
                    'lightgbm.sklearn.LGBMClassifier',
                ],
            )
            mlflow.log_artifact(vectorizer_path)

            save_json(
                {
                    'run_id': run.info.run_id,
                    'model_uri': model_info.model_uri,
                    'vectorizer_uri': mlflow.get_artifact_uri('tfidf_vectorizer.pkl'),
                },
                os.path.join(root_dir, 'experiment_info.json'),
            )

            mlflow.set_tags({
                'model_type': 'LightGBM',
                'task': 'Sentiment Analysis',
                'dataset': 'Reddit Comments',
            })

        logger.debug('Model evaluation completed')
    except Exception as e:
        logger.error('Failed to complete model evaluation: %s', e)
        raise


if __name__ == '__main__':
    main()