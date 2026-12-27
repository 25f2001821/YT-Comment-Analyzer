import pandas as pd
import pytest
from sklearn.metrics import accuracy_score, f1_score

from model_utils import load_staging


@pytest.fixture(scope='module')
def staging():
    return load_staging()


def to_frame(vectorizer, texts):
    matrix = vectorizer.transform(texts)
    return pd.DataFrame(matrix.toarray(), columns=vectorizer.get_feature_names_out())


def test_model_loads(staging):
    model, version, _ = staging
    assert model is not None, f'Version {version} did not load'


def test_signature_matches_vectorizer(staging):
    model, _, vectorizer = staging
    schema = model.metadata.get_input_schema()
    assert schema.input_names() == list(vectorizer.get_feature_names_out())
    assert len(model.predict(to_frame(vectorizer, ['great video']))) == 1


def test_performance(staging):
    model, _, vectorizer = staging
    data = pd.read_csv('data/interim/test_processed.csv').fillna('')
    predictions = model.predict(to_frame(vectorizer, data['clean_comment']))
    assert accuracy_score(data['category'], predictions) >= 0.80
    assert f1_score(data['category'], predictions, average='macro') >= 0.80