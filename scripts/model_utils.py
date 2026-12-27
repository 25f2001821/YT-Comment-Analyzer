"""Shared helpers for the model tests and promotion."""
import pickle

import mlflow

MODEL_NAME = 'yt_sentiment_model'


def load_by_alias(alias):
    """Return a model, its version and the vectorizer logged with it."""
    version = mlflow.MlflowClient().get_model_version_by_alias(MODEL_NAME, alias)
    model = mlflow.pyfunc.load_model(f'models:/{MODEL_NAME}/{version.version}')
    path = mlflow.artifacts.download_artifacts(version.tags['vectorizer_uri'])
    with open(path, 'rb') as file:
        vectorizer = pickle.load(file)
    return model, version.version, vectorizer


def load_staging():
    return load_by_alias('staging')