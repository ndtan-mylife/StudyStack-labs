from sort import sort, total


def test_sort():
    assert sort("Coffee 35000") == "food"


def test_total():
    assert total([("food", 35000), ("travel", 50000)]) == 85000
