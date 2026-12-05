"""
_R-Trees are trees that use spatial indexing, A.K.A. place all data in rectangles.
Then, you can access the data based on the rectangles they are in._
"""     
from utils import Review
from math import floor

    
class rEntry:
    """
    The class for an entry in an r-tree. It is different to the rNode class because a node can have more than one entries ([M/2, M] actually)
    """
    def __init__(self, data:Review):
        self.data = data
        self.point = (data.score, data.time, data.helpfulness_numerator, data.helpfulness_denominator)

class rNode:
    """
    The class for the node in an r-tree.
    """
    def __init__(self, is_leaf:bool=False, parent:rNode=None, entries:list[rEntry]=None):
        self.is_leaf = is_leaf
        self.parent = parent
        self.entries = entries
        
class rTree:
    """The class for the r-tree itself. Requires only the root node for definition. Contains all tree methods.
    """
    def __init__(self, root:rNode, M:int=4):
        self.root = root
        # max and min number of entries/node for anything other than the root
        # root has >2 entries unless it is a leaf
        self.max_epn = M
        self.min_epn = floor(M/2)
    