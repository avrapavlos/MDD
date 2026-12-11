from bisect import bisect_left, bisect_right
from operator import attrgetter
from operator import itemgetter
import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from utils import Review, import_data

class _Last:
    """Last dimension: a sorted array answered with binary search."""
    __slots__ = ("pts", "vals")

    def __init__(self, pts, key):
        self.pts = sorted(pts, key=key)
        self.vals = [key(p) for p in self.pts]

    def query(self, lo, hi, out):
        out.extend(self.pts[bisect_left(self.vals, lo):bisect_right(self.vals, hi)])


class _Node:
    __slots__ = ("lo", "hi", "left", "right", "point", "assoc")


class RangeTree:
    """
    d-dimensional range tree.
    keys: one function per dimension, each mapping a point to its coordinate,
          e.g. [attrgetter("Score"), attrgetter("Time"), ...].
    Query intervals are closed: lows[i] <= key_i(p) <= highs[i].
    Query time O(log^d n + k); space O(n log^(d-1) n).
    """

    def __init__(self, points, keys):
        self.keys = list(keys)
        self.d = len(self.keys)
        self.root = self._build(list(points), 0)

    def _build(self, pts, dim):
        if not pts:
            return None
        if dim == self.d - 1:
            return _Last(pts, self.keys[dim])
        pts.sort(key=self.keys[dim])
        return self._tree(pts, dim)

    def _tree(self, pts, dim):
        """pts is already sorted by keys[dim]."""
        key = self.keys[dim]
        node = _Node()
        node.lo, node.hi = key(pts[0]), key(pts[-1])
        if len(pts) == 1:
            node.point = pts[0]
            node.left = node.right = node.assoc = None
            return node
        node.point = None
        mid = len(pts) // 2
        node.left = self._tree(pts[:mid], dim)
        node.right = self._tree(pts[mid:], dim)
        node.assoc = self._build(list(pts), dim + 1)  # tree on next dimension
        return node

    def query(self, lows, highs):
        out = []
        if self.root is not None:
            self._query(self.root, 0, lows, highs, out)
        return out

    def _inside(self, p, start, lows, highs):
        return all(lows[i] <= self.keys[i](p) <= highs[i] for i in range(start, self.d))

    def _query(self, node, dim, lows, highs, out):
        lo, hi = lows[dim], highs[dim]
        if dim == self.d - 1:                    # node is a _Last
            node.query(lo, hi, out)
            return
        if node.hi < lo or node.lo > hi:         # disjoint
            return
        if lo <= node.lo and node.hi <= hi:      # canonical subtree: go one dimension deeper
            if node.point is not None:           # leaf: just check remaining dims
                if self._inside(node.point, dim + 1, lows, highs):
                    out.append(node.point)
            else:
                self._query(node.assoc, dim + 1, lows, highs, out)
            return
        self._query(node.left, dim, lows, highs, out)
        self._query(node.right, dim, lows, highs, out)


if __name__ == "__main__":
    path = "prepared_reviews"
    data = import_data(path)
    keys = [
        lambda r: int(r.score),
        lambda r: int(r.time),
        lambda r: int(r.helpfulness_numerator),
        lambda r: int(r.helpfulness_denominator)
    ]
    # temporary [:10000] because my RAM crashes with so many records and a 4D range_tree, so we test it with this for now
    # TODO: maybe somehow try to improve space O(nlogn) OR agree to compare the trees on only up to 20K entries
    tree = RangeTree(data[:10000], keys)
    lows  = [4, 1300000000, 5,   0]
    highs = [5, 1350000000, 100, 1000]
    res = tree.query(lows, highs)
    brute = [r for r in data[:10000]
             if all(lo <= k(r) <= hi for k, lo, hi in zip(keys, lows, highs))]
    assert len(brute) == len(res), (len(brute), len(res))
    print(len(res), "matches")
    print(len(brute)==len(res))