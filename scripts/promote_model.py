"""Promote staging to champion only if it scores higher."""
import mlflow
import pandas as pd
from sklearn.metrics import f1_score

from model_utils import MODEL_NAME, load_by_alias


def score(model, vectorizer, data):
    features = pd.DataFrame(
        vectorizer.transform(data['clean_comment']).toarray(),
        columns=vectorizer.get_feature_names_out(),
    )
    return f1_score(data['category'], model.predict(features), average='macro')


def main():
    client = mlflow.MlflowClient()
    aliases = client.get_registered_model(MODEL_NAME).aliases
    data = pd.read_csv('data/interim/test_processed.csv').fillna('')

    model, version, vectorizer = load_by_alias('staging')

    if 'champion' in aliases:
        if str(aliases['champion']) == str(version):
            print(f'Version {version} is already champion')
            return
        old_model, old_version, old_vectorizer = load_by_alias('champion')
        new_score = score(model, vectorizer, data)
        old_score = score(old_model, old_vectorizer, data)
        print(f'staging v{version}: {new_score:.4f}, champion v{old_version}: {old_score:.4f}')
        if new_score <= old_score:
            print('Not better, keeping the current champion')
            return

    client.set_registered_model_alias(MODEL_NAME, 'champion', version)
    print(f'Version {version} is now champion')


if __name__ == '__main__':
    main()