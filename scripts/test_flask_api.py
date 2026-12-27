import pytest

from flask_app import app as backend

COMMENTS = [
    {'text': text, 'likes': 1, 'date': '2026-12-01', 'author': text, 'replies': 0}
    for text in ['This is a great video', 'Very bad explanation', 'It is okay']
]


@pytest.fixture
def client(monkeypatch):
    # No real YouTube calls, so no API key or quota is needed.
    monkeypatch.setattr(backend, 'fetch_comments', lambda *args, **kwargs: COMMENTS)
    return backend.app.test_client()


def test_analyze(client):
    response = client.post('/analyze', json={'video_id': 'abc'})
    assert response.status_code == 200
    data = response.get_json()
    assert data['total'] == 3
    assert all(c['sentiment'] in (-1, 0, 1) for c in data['comments'])


@pytest.mark.parametrize('path', ['/analyze', '/insights'])
def test_video_id_is_required(client, path):
    assert client.post(path, json={}).status_code == 400