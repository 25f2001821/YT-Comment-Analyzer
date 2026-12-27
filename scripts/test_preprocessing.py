from src.data.data_preprocessing import preprocess_comment


def test_keeps_negation():
    assert 'not' in preprocess_comment('This is NOT good').split()


def test_removes_newlines_and_uppercase():
    result = preprocess_comment('Great\nVIDEO')
    assert result == result.lower()
    assert '\n' not in result