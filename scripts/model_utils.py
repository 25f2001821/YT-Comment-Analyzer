"""Shared helpers for the model tests."""
import pickle

import mlflow

MODEL_NAME = 'yt_sentiment_model'


def load_staging():
    """Return the staging model, its version and the vectorizer logged with it."""
    version = mlflow.MlflowClient().get_model_version_by_alias(MODEL_NAME, 'staging')
    model = mlflow.pyfunc.load_model(f'models:/{MODEL_NAME}/{version.version}')
    path = mlflow.artifacts.download_artifacts(version.tags['vectorizer_uri'])
    with open(path, 'rb') as file:
        vectorizer = pickle.load(file)
    return model, version.version, vectorizer