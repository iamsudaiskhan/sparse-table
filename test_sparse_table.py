import random
from bisect import insort

import pytest

from sparse_table import SparseTable

SIZES, FACTORS = [1, 2, 5, 10, 15, 30, 60], [2, 2.5, 2, 1.5, 2, 2]


def check(table, expected):
    assert list(table) == expected
    m = len(table.slots)
    order = [(table.head + i) % m for i in range(m)]
    values = [table.slots[j] for j in order]
    assert values == sorted(values)
    assert table.real[order[-1]]
    for key in expected:
        assert table.lookup(key)[1]


@pytest.mark.parametrize("seed", range(200))
def test_matches_a_sorted_list(seed):
    rng = random.Random(seed)
    first = rng.randrange(200)
    table, expected = SparseTable(SIZES, FACTORS, first), [first]
    for _ in range(150):
        key = rng.randrange(200)
        if key in expected and len(expected) > 1:
            table.delete(key)
            expected.remove(key)
        elif key not in expected and len(expected) < 60:
            table.insert(key)
            insort(expected, key)
        assert table.lookup(key)[1] == (key in expected)
        check(table, expected)


def test_known_layout():
    table = SparseTable(SIZES, FACTORS, 3)
    for key, layout in [(5, "[5, >3<]"), (6, "[6, >3<, 5, 5, 5]"), (4, "[6, >3<, 4, 5, 5]"),
                        (10, "[6, 10, >3<, 4, 5]")]:
        table.insert(key)
        assert str(table) == layout


def test_full_table_raises():
    table = SparseTable([1, 2], [2], 1)
    table.insert(2)
    with pytest.raises(OverflowError):
        table.insert(3)
