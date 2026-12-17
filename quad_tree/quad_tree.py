"""
_Quad-Trees are trees that recursively split space into 2^k equal cells (k = number of dimensions).
For k=2 we get the classic quadtree (NE, NW, SW, SE). For the project (k=4: Score, Time,
HelpfulnessNumerator, HelpfulnessDenominator) every internal node has 2^4 = 16 children._
"""
from utils import Review
from rect import Rect, rect_from_point
import heapq
from collections import deque


class qEntry:
    """
    entry of the quad tree = one stored review (always lives in a leaf).

    """
    def __init__(self, data:Review=None):
        if data is None:
            raise QuadTreeError("Action Blocked. Reason: tried to make an empty qEntry (no data means no point).")
        self.data = data
        self.point = tuple(data.to_point())
        self.rect = rect_from_point(self.point)

    def __repr__(self):
        return f"qEntry({self.point}, {self.data})"


class qNode:
    """
    node of the quad tree. 

    """
    def __init__(self, lo:tuple, hi:tuple, depth:int=0, parent=None, index:int=None):
        self.lo = tuple(lo)
        self.hi = tuple(hi)
        self.mid = tuple((a+b)/2 for a, b in zip(self.lo, self.hi))
        self.depth = depth
        self.parent = parent
        self.index = index            
        self.children:list["qNode"] = None
        self.entries:list[qEntry] = []
        self.count = 0                
        self._rect = None

    def __repr__(self):
        kind = "leaf" if self.is_leaf else "internal"
        return f"qNode({kind}, depth={self.depth}, index={self.index}, count={self.count}, lo={self.lo}, hi={self.hi})"

    @property
    def is_leaf(self) -> bool: return self.children is None
    @property
    def dims(self) -> int: return len(self.lo)

    def rect(self) -> Rect:
        """cell of the node as a Rect """
        if self._rect is None:
            self._rect = rect_from_point(self.lo).mbr(rect_from_point(self.hi))
        return self._rect

    def contains(self, point) -> bool:
        return all(l <= p <= h for l, p, h in zip(self.lo, point, self.hi))

    def child_index(self, point) -> int:
        """Lecture rule: upper half iff p[d] > mid[d]."""
        idx = 0
        for d, (p, m) in enumerate(zip(point, self.mid)):
            if p > m:
                idx |= 1 << d
        return idx

    def child_bounds(self, idx:int):
        lo, hi = [], []
        for d in range(self.dims):
            if (idx >> d) & 1:
                lo.append(self.mid[d]); hi.append(self.hi[d])
            else:
                lo.append(self.lo[d]); hi.append(self.mid[d])
        return tuple(lo), tuple(hi)

    def subdivide(self):
        """Turns a leaf into an internal node with 2^k new leaves - pushes its entries down. """
        if not self.is_leaf:
            raise QuadTreeError("Action Blocked. Reason: tried to subdivide an internal node.")
        self.children = []
        for i in range(1 << self.dims):
            lo, hi = self.child_bounds(i)
            self.children.append(qNode(lo, hi, self.depth+1, parent=self, index=i))
        for e in self.entries:
            c = self.children[self.child_index(e.point)]
            c.entries.append(e)
            c.count += 1
        self.entries = []

    def collapse(self):
        """gathers every entry of the subtree into this node, which becomes a leaf."""
        if self.is_leaf: return
        gathered = []
        stack = [self]
        while stack:
            n = stack.pop()
            if n.is_leaf: gathered.extend(n.entries)
            else: stack.extend(n.children)
        for c in self.children:
            c.parent = None
        self.children = None
        self.entries = gathered
        self.count = len(gathered)


class QuadTree:
    """
    the (k-dimensional) quad tree.

    """
    def __init__(self, capacity:int=1, max_depth:int=20, bounds:tuple=None):
        if capacity < 1:
            raise QuadTreeError("Action Blocked. Reason: capacity must be >= 1.")
        self.capacity = capacity
        self.max_depth = max_depth
        self.root:qNode = qNode(*bounds) if bounds is not None else None
        self.size = 0

    def __repr__(self):
        k = self.root.dims if self.root else "?"
        return f"QuadTree(k={k}, fanout={2**k if self.root else '?'}, capacity={self.capacity}, " \
               f"#leafEntries={self.size}, height={self.height()})"

    
    def build(self, reviews:list[Review]):
        """bulk recursive construction."""
        entries = [qEntry(r) for r in reviews]
        if not entries:
            self.root, self.size = None, 0
            return self
        if self.root is not None and all(self.root.contains(e.point) for e in entries):
            lo, hi = self.root.lo, self.root.hi
        else:
            k = len(entries[0].point)
            lo = tuple(min(e.point[d] for e in entries) for d in range(k))
            hi = tuple(max(e.point[d] for e in entries) for d in range(k))
        self.root = qNode(lo, hi)
        self._build_rec(self.root, entries)
        self.size = len(entries)
        return self

    def _build_rec(self, node:qNode, entries:list[qEntry]):
        node.count = len(entries)
        if len(entries) <= self.capacity or node.depth >= self.max_depth:
            node.entries = entries
            return
        buckets = [[] for _ in range(1 << node.dims)]
        for e in entries:
            buckets[node.child_index(e.point)].append(e)
        node.children = []
        for i, bucket in enumerate(buckets):
            lo, hi = node.child_bounds(i)
            child = qNode(lo, hi, node.depth+1, parent=node, index=i)
            node.children.append(child)
            self._build_rec(child, bucket)

    
    def height(self) -> int:
        """number of levels."""
        if self.root is None: return 0
        best, stack = 0, [self.root]
        while stack:
            n = stack.pop()
            best = max(best, n.depth)
            if not n.is_leaf: stack.extend(n.children)
        return best + 1

    def nodes(self):
        """generator of all nodes."""
        if self.root is None: return
        stack = [self.root]
        while stack:
            n = stack.pop()
            yield n
            if not n.is_leaf: stack.extend(reversed(n.children))

    def leaves(self) -> list[qNode]:
        return [n for n in self.nodes() if n.is_leaf]

    def leaf_entries(self, node:qNode=None) -> list[qEntry]:
        if node is None: node = self.root
        if node is None: return []
        res, stack = [], [node]
        while stack:
            n = stack.pop()
            if n.is_leaf: res.extend(n.entries)
            else: stack.extend(n.children)
        return res

    def stats(self) -> dict:
        nodes = list(self.nodes())
        leaves = [n for n in nodes if n.is_leaf]
        return {
            "points": self.size,
            "nodes": len(nodes),
            "internal_nodes": len(nodes) - len(leaves),
            "leaves": len(leaves),
            "empty_leaves": sum(1 for n in leaves if not n.entries),
            "height": self.height(),
            "max_leaf_load": max((len(n.entries) for n in leaves), default=0),
        }

    def search(self, query:Rect, node:qNode=None) -> list[qEntry]:
        """search for entries inside the node and return them."""
        if node is None: node = self.root
        if node is None or node.count == 0: return []
        res, stack = [], [node]
        while stack:
            n = stack.pop()
            if query.contains_point(n.lo) and query.contains_point(n.hi):
                res.extend(self.leaf_entries(n))
                continue
            if n.is_leaf:
                for e in n.entries:
                    if query.contains_point(e.point): res.append(e)
            else:
                for c in n.children:
                    if c.count and c.rect().intersects(query):
                        stack.append(c)
        return res

    def range_query(self, lo:tuple, hi:tuple) -> list[qEntry]:
        """search with the box [lo, hi]."""
        return self.search(rect_from_point(tuple(lo)).mbr(rect_from_point(tuple(hi))))

    def match(self, point:tuple) -> list[qEntry]:
        """Returns search for a point."""
        return self.search(rect_from_point(tuple(point)))

    def knn(self, point:tuple, k:int) -> list[qEntry]:
        """returns K-Nearest-Neighbors to a point, sorted by distance."""
        if self.root is None or k <= 0: return []
        counter = 0
        heap = [(0, counter, self.root)]
        result = []
        while heap and len(result) < k:
            (dist, _, x) = heapq.heappop(heap)
            if isinstance(x, qEntry):
                result.append(x)
            elif x.is_leaf:
                for e in x.entries:
                    counter += 1
                    heapq.heappush(heap, (e.rect.min_dist(point), counter, e))
            else:
                for c in x.children:
                    if c.count:
                        counter += 1
                        heapq.heappush(heap, (c.rect().min_dist(point), counter, c))
        return result

    def insert(self, entry:qEntry):
        if isinstance(entry, Review): entry = qEntry(entry)
        if self.root is None:
            self.root = qNode(entry.point, entry.point)
        if not self.root.contains(entry.point):
            self._grow(entry.point)
        node = self.root
        while not node.is_leaf:
            node.count += 1
            node = node.children[node.child_index(entry.point)]
        node.entries.append(entry)
        node.count += 1
        while len(node.entries) > self.capacity and node.depth < self.max_depth:
            node.subdivide()
            node = node.children[node.child_index(entry.point)]
        self.size += 1

    def _grow(self, point):
        """point outside the root cell."""
        lo, hi = list(self.root.lo), list(self.root.hi)
        for d, p in enumerate(point):
            while not (lo[d] <= p <= hi[d]):
                span = (hi[d] - lo[d]) or max(abs(p - lo[d]), 1)
                if p < lo[d]: lo[d] -= span
                else: hi[d] += span
        entries = self.leaf_entries()
        self.root = qNode(tuple(lo), tuple(hi))
        self._build_rec(self.root, entries)

    def find_leaf(self, review:Review):
        """returns (leaf, entry)."""
        if self.root is None: return None
        point = tuple(review.to_point())
        if not self.root.contains(point): return None
        node = self.root
        while not node.is_leaf:
            node = node.children[node.child_index(point)]
        for e in node.entries:
            if e.data is review: 
                return node, e
        return None

    def delete(self, review:Review) -> bool:
        found = self.find_leaf(review)
        if found is None:
            return False
        leaf, entry = found
        for i, e in enumerate(leaf.entries):
            if e is entry:
                del leaf.entries[i]
                break
        n = leaf
        while n is not None:
            n.count -= 1
            n = n.parent
        self.size -= 1
        self.condense_tree(leaf)
        return True

    def condense_tree(self, leaf:qNode):
        """merge back."""
        target, n = None, leaf.parent
        while n is not None:
            if n.count <= self.capacity: target = n
            n = n.parent
        if target is not None:
            target.collapse()

    def update(self, review:Review, **changes) -> bool:
        if not self.delete(review):
            return False
        for field, value in changes.items():
            setattr(review, field, value)
        self.insert(qEntry(data=review))
        return True

    def neighbor(self, v:qNode, dim:int, positive:bool=True) -> qNode:
        if v is self.root or v.parent is None:
            return None
        u = v.parent
        bit = 1 << dim
        on_far_side = bool(v.index & bit) == positive
        if not on_far_side:                  
            return u.children[v.index ^ bit]
        mu = self.neighbor(u, dim, positive)
        if mu is None or mu.is_leaf:
            return mu
        return mu.children[v.index ^ bit]   

    def _directions(self):
        return [(d, s) for d in range(self.root.dims) for s in (True, False)]

    def _needs_split(self, leaf:qNode) -> bool:
        for d, s in self._directions():
            mu = self.neighbor(leaf, d, s)
            if mu is None or mu.is_leaf: continue
            bit = 1 << d
            for c in mu.children:
                if bool(c.index & bit) != s and not c.is_leaf:  # children facing back toward `leaf`
                    return True
        return False

    def balance(self):
        """balanceQuadTree(T)."""
        if self.root is None: return self
        L = deque(self.leaves())
        while L:
            mu = L.popleft()
            if not mu.is_leaf or (mu.parent is None and mu is not self.root):
                continue                     # already split, or removed from the tree
            if self._needs_split(mu):
                mu.subdivide()
                L.extend(mu.children)
                for d, s in self._directions():
                    nb = self.neighbor(mu, d, s)
                    if nb is not None and nb.is_leaf and nb.depth < mu.depth:
                        L.append(nb)
        return self

    def is_balanced(self) -> bool:
        return not any(self._needs_split(l) for l in self.leaves())


class QuadTreeError(Exception):
    def __init__(self, msg):
        super().__init__(msg)
