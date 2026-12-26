import json
import logging
import os
import pickle

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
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


import json
import logging
import os
import pickle

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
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
    df = pd.read_csv(file_path)
    df.fillna('', inplace=True)
    logger.debug('Data loaded from %s', file_path)
    return df


def load_pickle(file_path: str):
    """Load a pickled object."""
    with open(file_path, 'rb') as file:
        obj = pickle.load(file)
    logger.debug('Loaded %s', file_path)
    return obj


def save_confusion_matrix(cm, labels, file_path: str) -> None:
    """Save the confusion matrix as an image."""
    plt.figure(figsize=(8, 6))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
                xticklabels=labels, yticklabels=labels)
    plt.title('Confusion Matrix for Test Data')
    plt.xlabel('Predicted')
    plt.ylabel('Actual')
    plt.savefig(file_path)
    plt.close()


def main():
    try:
        root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../'))

        model = load_pickle(os.path.join(root_dir, 'lgbm_model.pkl'))
        vectorizer = load_pickle(os.path.join(root_dir, 'tfidf_vectorizer.pkl'))
        test_data = load_data(os.path.join(root_dir, 'data/interim/test_processed.csv'))

        X_test = vectorizer.transform(test_data['clean_comment'].values)
        y_test = test_data['category'].values
        y_pred = model.predict(X_test)

        report = classification_report(y_test, y_pred, output_dict=True)
        with open(os.path.join(root_dir, 'metrics.json'), 'w') as file:
            json.dump(report, file, indent=4)

        cm = confusion_matrix(y_test, y_pred, labels=model.classes_)
        save_confusion_matrix(cm, model.classes_,
                              os.path.join(root_dir, 'confusion_matrix.png'))

        logger.debug('Model evaluation completed')
    except Exception as e:
        logger.error('Failed to complete model evaluation: %s', e)
        raise


if __name__ == '__main__':
    main()
