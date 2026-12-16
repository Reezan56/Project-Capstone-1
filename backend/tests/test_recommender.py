from app.recommender import MovieRecommender

def test_score_normalization():
    values = MovieRecommender._normalize({1: 2.0, 2: 4.0})
    assert values[1] == 0.0
    assert values[2] == 1.0

def test_constant_normalization():
    assert MovieRecommender._normalize({1: 3.0, 2: 3.0}) == {1: 1.0, 2: 1.0}
