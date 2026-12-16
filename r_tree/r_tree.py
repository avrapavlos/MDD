"""
_R-Trees are trees that use spatial indexing, A.K.A. place all data in rectangles.
Then, you can access the data based on the rectangles they are in._
"""     
from utils import Review
from math import floor
from rect import Rect, rect_from_point
import heapq
from itertools import combinations

    
class rEntry:
    """
    The class for an entry in an r-tree. It is different to the rNode class because a node can have more than one entries ([M/2, M] actually)
    """
    def __init__(self, data:Review=None, child=None):
        self.data = self.point = self.child = None
        if child is None and data is not None:
            self.data = data
            self.point = data.to_point()
            self.rect = rect_from_point(self.point)
        elif data is None and child is not None:
            self.child = child
            self.rect = child.mbr()
        else:
            raise rTreeError("Action Blocked. Reason: Either tried to make an entry with both data and children (data is in the leafs and leafs cant have children), or tried to make an empty Entry (but without data nor children we cant calculate the mbr)!")
    
    def __repr__(self):
        if self.data is not None:
            return f"Leaf rEntry({self.rect=}, {self.data}, {self.point})"
        else:
            return f"Node-Parent rEntry({self.rect=})"
    

class rNode:
    """
    The class for the node in an r-tree.
    """
    def __init__(self, is_leaf:bool=False, parent=None):
        self.is_leaf = is_leaf
        self.parent = parent
        self.entries:list[rEntry] = []
    
    def __repr__(self):
        return f"rNode({self.is_leaf=}, #entries={len(self.entries)})"
    
    def mbr(self) -> Rect:
        if not self.entries:
            raise rTreeError("Action Blocked. Reason: asked to make mbr for a node with no entries. Cannot make rectangle with no points.")
        temp = self.entries[0].rect
        for entry in self.entries[1:]:
            temp = temp.mbr(entry.rect)
        return temp
    def overflows(self, M) -> bool: return len(self.entries)>M
    def underflows(self, m) -> bool:
        """For internal nodes, it should be entries>m. For root it should be entries>2. For roots that are also leaves, idk.""" 
        return len(self.entries)<m if self.parent is not None else (
            len(self.entries)<2 if not self.is_leaf
            else False
        )
    def add_entry(self, entry:rEntry):
        if (not self.is_leaf and entry.data is not None) or (self.is_leaf and entry.child is not None):
            raise rTreeError("Action Blocked. Reason: Node-Entry mismatch (tried to insert non-leaf entry to leaf or leaf entry to internal node).")
        self.entries.append(entry)
        if not self.is_leaf:
            entry.child.parent = self
    def remove_entry(self, entry:rEntry):
        self.entries.remove(entry)
        # IMPORTANT: never EVER add __eq__ to this class! If we do, entries.remove might target the wrong entry.
    def entry_in_parent(self) -> rEntry:
        """Returns the entry in this nodes parent that points to this node."""
        if self.parent is None:
            raise rTreeError("Action Blocked. Reason: tried to find the parent of the root! Root has no parents.")
        for e in self.parent.entries:
            if e.child == self:
                return e
        raise rTreeError("Warning! Tried to find entry in parent but there are no entries that match this node.")
    def split(self, m) -> "rNode":
        """Quadratic split. Keeps one group in self, returns a new sibling node with the other."""
        remaining = self.entries
        self.entries = []
        new_node = rNode(is_leaf=self.is_leaf)
        def waste(a,b):
            big = a.rect.mbr(b.rect)
            return (big.volume()-a.rect.volume()-b.rect.volume(), big.margin())
        s1, s2 = max(combinations(remaining, 2), key=lambda p: waste(*p))
        remaining.remove(s1)
        remaining.remove(s2)
        self.add_entry(s1)
        new_node.add_entry(s2)
        r1, r2 = s1.rect, s2.rect
        while remaining:
            if len(self.entries) + len(remaining) == m:
                for e in remaining:
                    self.add_entry(e)
                break
            if len(new_node.entries) + len(remaining) == m:
                for e in remaining:
                    new_node.add_entry(e)
                break
            e = max(remaining, key=lambda e: abs(r1.enlargement_cost(e.rect)-r2.enlargement_cost(e.rect)))
            remaining.remove(e)
            d1, d2 = r1.enlargement_cost(e.rect), r2.enlargement_cost(e.rect)
            if (d1, r1.volume(), len(self.entries)) <= (d2, r2.volume(), len(new_node.entries)):
                self.add_entry(e)
                r1 = r1.mbr(e.rect)
            else:
                new_node.add_entry(e)
                r2 = r2.mbr(e.rect)
        return new_node
        
class rTree:
    """The class for the r-tree itself. Requires only the root node for definition. Contains all tree methods.
    """
    def __init__(self, M:int=4, root:rNode=None):
        # max and min number of entries/node for anything other than the root
        # root has >2 entries unless it is a leaf
        self.max_epn = M
        self.min_epn = floor(M/2)
        if root is None:
            self.root = rNode(is_leaf=True)
        else:
            self.root = root
        self.size = 0
    
    def __repr__(self):
        return f"M={self.max_epn}, m={self.min_epn}, #leafEntries={self.size}, height={self.height()}"
    
    def height(self) -> int:
        """Counts the height of the tree."""
        h = 1
        curr = self.root
        while not curr.is_leaf:
            h+=1
            curr=curr.entries[0].child
        return h
    
    def leaf_entries(self, node:rNode=None) -> list[rEntry]:
        if node is None and self.root.is_leaf: return self.root.entries
        elif node is None: node = self.root
        if node.is_leaf: return node.entries
        leaf = []
        for entry in node.entries:
            leaf.extend(self.leaf_entries(entry.child))
        return leaf
    
    def search(self, query:Rect, node:rNode=None) -> list[rEntry]:
        """Given a rectangle, we search for entries inside it and return them."""
        res = []
        if node is None: node = self.root
        if node.is_leaf:
            for e in node.entries:
                if query.contains_point(e.point): res.append(e)
        else:
            for e in node.entries:
                if e.rect.intersects(query):
                    res.extend(self.search(query, e.child))
        return res
        
    def match(self, point:tuple) -> list[rEntry]:
        """Returns search for a point."""
        return self.search(rect_from_point(point))
    
    def knn(self, point:tuple, k:int) -> list[rEntry]:
        """Returns K-Nearest-Neighbors to a point, sorted by distance asc."""
        counter = 0
        heap = [(0, counter, self.root)]
        result = []
        while heap and len(result)<k:
            (dist, _, x) = heapq.heappop(heap)
            if isinstance(x, rEntry):
                result.append(x)
            else:
                for e in x.entries:
                    counter+=1
                    heapq.heappush(heap, (e.rect.min_dist(point), counter, e if x.is_leaf else e.child))
        return result
    
    def adjust_tree(self, node:rNode, new_node:rNode=None):
        while node is not self.root:
            parent = node.parent
            node.entry_in_parent().rect = node.mbr()
            if new_node is not None:
                parent.add_entry(rEntry(child=new_node))
                new_node = parent.split(self.min_epn) if parent.overflows(self.max_epn) else None
            node = parent
        if new_node is not None:
            # split the root
            new_root = rNode(is_leaf=False)
            new_root.add_entry(rEntry(child=self.root))
            new_root.add_entry(rEntry(child=new_node))
            self.root = new_root
        return
    
    def choose_node(self, rect:Rect, level:int=0) -> rNode:
        """Stops at the given level (0 = leaf)."""
        node = self.root
        node_level = self.height() - 1 # the root's level
        while node_level > level:
            node = min(node.entries, key=lambda e: (
                e.rect.enlargement_cost(rect), e.rect.volume(), e.rect.margin()
            )).child
            node_level -= 1
        return node

    def _insert_at(self, entry:rEntry, level:int=0):
        node = self.choose_node(entry.rect, level)
        node.add_entry(entry)
        new_node = node.split(self.min_epn) if node.overflows(self.max_epn) else None
        self.adjust_tree(node, new_node)

    def insert(self, entry:rEntry):
        self._insert_at(entry, 0)
        self.size += 1
    
    def find_leaf(self, review:Review, node:rNode=None):
        """Returns (leaf, entry) holding this exact review, or None."""
        if node is None: node = self.root
        point = review.to_point()
        if node.is_leaf:
            for e in node.entries:
                if e.data is review: # identity, not just same point
                    return node, e
            return None
        for e in node.entries:
            if e.rect.contains_point(point):
                found = self.find_leaf(review, e.child)
                if found: return found
        return None

    def delete(self, review:Review) -> bool:
        found = self.find_leaf(review)
        if found is None:
            return False
        leaf, entry = found
        leaf.remove_entry(entry)
        self.size -= 1
        self.condense_tree(leaf)
        return True

    def condense_tree(self, node:rNode):
        orphans = [] # (entry, level) pairs
        level = 0
        while node is not self.root:
            parent = node.parent
            if node.underflows(self.min_epn):
                parent.remove_entry(node.entry_in_parent())
                orphans.extend((e, level) for e in node.entries)
                node.parent = None
            else:
                node.entry_in_parent().rect = node.mbr()
            node = parent
            level += 1

        for e, lvl in orphans:
            self._insert_at(e, lvl)

        if not self.root.is_leaf and len(self.root.entries) == 1:
            self.root = self.root.entries[0].child
            self.root.parent = None
    
    def update(self, review:Review, **changes) -> bool:
        """e.g. tree.update(r, score=5, helpfulness_numerator=3)"""
        if not self.delete(review):
            return False
        for field, value in changes.items():
            setattr(review, field, value)
        self.insert(rEntry(data=review))
        return True
        
class rTreeError(Exception):
    def __init__(self, msg):
        super().__init__(msg)
    
# tests ahead
tree = rTree(M=4)
same = [Review(i, "p", "u", "n", 1, 2, 5, 1000, "", "") for i in range(20)]  # 20 reviews, same point
for r in same:
    tree.insert(rEntry(data=r))
assert len(tree.match(same[0].to_point())) == 20
for i, r in enumerate(same):
    assert tree.delete(r)
    left = {e.data.rev_id for e in tree.match(r.to_point())}
    assert r.rev_id not in left and len(left) == 19 - i
assert tree.size == 0 and tree.root.is_leaf