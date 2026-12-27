"""Give the tested staging version the 'champion' (production) alias."""
import mlflow

from model_utils import MODEL_NAME


def main():
    client = mlflow.MlflowClient()
    version = client.get_model_version_by_alias(MODEL_NAME, 'staging').version
    client.set_registered_model_alias(MODEL_NAME, 'champion', version)
    print(f'Version {version} is now champion')


if __name__ == '__main__':
    main()