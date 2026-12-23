"""A sparse table: a sorted circular array that keeps gaps so inserts move few keys.

Every gap (dummy slot) repeats the next real key, so binary search still works.
Run a list of actions from a JSON file: python sparse_table.py example.json
"""
import json
import sys


class SparseTable:
    def __init__(self, sizes, factors, key, level=1):
        # With up to sizes[k] real keys, the table has sizes[k-1] * factors[k-1] slots.
        self.sizes, self.factors, self.level = sizes, factors, level
        self._spread([key])

    def __len__(self):
        return sum(self.real)

    def __iter__(self):
        """Real keys in sorted order."""
        m = len(self.slots)
        for i in range(m):
            j = (self.head + i) % m
            if self.real[j]:
                yield self.slots[j]

    def __str__(self):
        return "[" + ", ".join(
            f">{k}<" if i == self.head else str(k) for i, k in enumerate(self.slots)) + "]"

    def _spread(self, keys):
        """Rebuild the table with the keys spaced as evenly as possible."""
        m, n = int(self.sizes[self.level - 1] * self.factors[self.level - 1]), len(keys)
        self.slots, self.real, self.head = [], [], 0
        for i, key in enumerate(keys):
            width = m // n + ((i + 1) * (m % n) // n - i * (m % n) // n)
            self.slots += [key] * width
            self.real += [False] * (width - 1) + [True]

    def _first_not_below(self, key):
        """Offset from the head of the first slot whose value is >= key."""
        low, high, m = 0, len(self.slots), len(self.slots)
        while low < high:
            mid = (low + high) // 2
            if self.slots[(self.head + mid) % m] < key:
                low = mid + 1
            else:
                high = mid
        return low

    def lookup(self, key):
        """Return (slot, found). If not found, slot is where the key would go."""
        m = len(self.slots)
        offset = self._first_not_below(key)
        slot = (self.head + offset) % m
        return slot, offset < m and self.slots[slot] == key

    def insert(self, key):
        if self.lookup(key)[1]:
            return
        if len(self) == self.sizes[self.level]:
            if self.level + 1 >= len(self.sizes):
                raise OverflowError("table is full: add another size")
            self.level += 1
            self._spread(list(self))
        m = len(self.slots)
        start = self._first_not_below(key)
        # Shift real keys right until a gap absorbs the move.
        end = start
        while self.real[(self.head + end) % m]:
            end += 1
        for i in range(end, start, -1):
            self.slots[(self.head + i) % m] = self.slots[(self.head + i - 1) % m]
        self.slots[(self.head + start) % m] = key
        self.real[(self.head + end) % m] = True
        if end >= m:  # the largest key wrapped into the first slot
            self.head = (self.head + 1) % m

    def delete(self, key):
        slot, found = self.lookup(key)
        if not found or len(self) == 1:
            return
        m = len(self.slots)
        while not self.real[slot]:
            slot = (slot + 1) % m
        self.real[slot] = False
        following = self.slots[(slot + 1) % m]
        while not self.real[slot] and self.slots[slot] == key:
            self.slots[slot] = following
            slot = (slot - 1) % m
        while not self.real[(self.head - 1) % m]:  # the largest key was removed
            self.head = (self.head - 1) % m
        if self.level > 1 and len(self) == self.sizes[self.level - 2]:
            self.level -= 1
            self._spread(list(self))


def run(spec):
    table = SparseTable(spec["nn"], spec["mm"], spec["x"], spec["k"])
    yield f"CREATE {table}"
    for step in spec["actions"]:
        action, key = step["action"], step["key"]
        if action == "lookup":
            slot, found = table.lookup(key)
            yield f"LOOKUP {key}: " + (f"found at {slot}" if found else f"not found, would go at {slot}")
        else:
            getattr(table, action)(key)
            yield f"{action.upper()} {key} {table}"


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: python sparse_table.py <actions.json>")
    with open(sys.argv[1]) as f:
        print("\n".join(run(json.load(f))))
