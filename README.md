# Sparse table

[![tests](https://github.com/iamsudaiskhan/sparse-table/actions/workflows/tests.yml/badge.svg)](https://github.com/iamsudaiskhan/sparse-table/actions/workflows/tests.yml)

A sorted array that stays sorted without moving everything on each insert. It works like a bookshelf with gaps: a new book only pushes its neighbours as far as the next gap.

Pure Python, no dependencies.

```python
>>> from sparse_table import SparseTable
>>> table = SparseTable(sizes=[1, 2, 5, 10], factors=[2, 2.5, 2], key=3)
>>> table.insert(5); table.insert(6); table.insert(4)
>>> print(table)
[6, >3<, 4, 5, 5]
>>> table.lookup(5)
(3, True)
```

`>3<` marks the head, where the smallest key starts. The array is circular, so 6 wraps round to the front.

## How it works

- **Gaps hold copies.** An empty slot repeats the next real key, so binary search needs no special case for gaps.
- **Insert** finds the slot by binary search, then shifts keys right until a gap absorbs the move.
- **Delete** turns the slot back into a gap.
- **Rebuild** happens when the table gets too full or too empty. Keys are spread out evenly again.

## Tests

```bash
pip install pytest
pytest
```

The main test runs 200 random sequences of 150 inserts and deletes, and compares the table with a plain sorted list after every step.

To run a list of actions from a file: `python sparse_table.py example.json`
