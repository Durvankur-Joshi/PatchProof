from src.cart import total


def test_discount():
    assert total([200, 200], 10) == 360
