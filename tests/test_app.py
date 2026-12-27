import pandas as pd
from sklearn.metrics import f1_score

from flask_app.app import app, model, vectorizer


def test_model_performance():
    df = pd.read_csv('data/interim/test_processed.csv').fillna('')
    predictions = model.predict(vectorizer.transform(df['clean_comment']))
    assert f1_score(df['category'], predictions, average='macro') >= 0.80


def test_analyze_requires_video_id():
    response = app.test_client().post('/analyze', json={})
    assert response.status_code == 400