"""
_R-Trees are trees that use spatial indexing, A.K.A. place all data in rectangles.
Then, you can access the data based on the rectangles they are in._
"""     
from utils import Review
from math import floor
from rect import Rect, rect_from_point
import heapq

    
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
    def overflows(self, M): return len(self.entries)>M
    def underflows(self, m):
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
    
    def choose_leaf(self, rect:Rect) -> rNode:
        node = self.root
        while not node.is_leaf:
            arr = []
            for e in node.entries:
                arr.append((e.rect.enlargement_cost(rect), e.rect.volume(), e.rect.margin(), e))
            _, _, _, _, n = min(arr)
            node = n.child
        return node
    
class rTreeError(Exception):
    def __init__(self, msg):
        super().__init__(msg)
    