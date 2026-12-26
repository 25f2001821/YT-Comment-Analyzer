import json
import logging
import os

import mlflow
from dotenv import load_dotenv

# logging configuration
logger = logging.getLogger('model_registration')
logger.setLevel('DEBUG')

console_handler = logging.StreamHandler()
console_handler.setLevel('DEBUG')

file_handler = logging.FileHandler('model_registration_errors.log')
file_handler.setLevel('ERROR')

formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
console_handler.setFormatter(formatter)
file_handler.setFormatter(formatter)

logger.addHandler(console_handler)
logger.addHandler(file_handler)


def load_model_info(file_path: str) -> dict:
    """Load the model info from a JSON file."""
    try:
        with open(file_path, 'r') as file:
            model_info = json.load(file)
        logger.debug('Model info loaded from %s', file_path)
        return model_info
    except FileNotFoundError:
        logger.error('File not found: %s', file_path)
        raise
    except Exception as e:
        logger.error('Unexpected error occurred while loading the model info: %s', e)
        raise


def register_model(model_name: str, model_info: dict):
    """Register the model and give it the 'staging' alias."""
    try:
        version = mlflow.register_model(model_info['model_uri'], model_name).version

        client = mlflow.MlflowClient()
        client.set_model_version_tag(
            model_name, version, 'vectorizer_uri', model_info['vectorizer_uri'])
        client.set_registered_model_alias(model_name, 'staging', version)

        logger.debug('Registered %s version %s as staging', model_name, version)
    except Exception as e:
        logger.error('Error during model registration: %s', e)
        raise


def main():
    try:
        load_dotenv()
        mlflow.set_tracking_uri(os.environ['MLFLOW_TRACKING_URI'])

        model_info = load_model_info('experiment_info.json')
        register_model('yt_sentiment_model', model_info)
    except Exception as e:
        logger.error('Failed to complete the model registration process: %s', e)
        raise


if __name__ == '__main__':
    main()