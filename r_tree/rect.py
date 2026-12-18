"""Helper class for anything that requires rectangles"""
from math import prod, hypot

class Rect:
    """
    Helper class for r-tree nodes.
    """
    
    def __init__(self, min_vals:tuple, max_vals:tuple):
        """
        _Since we are working with >2 dimensions, using points would make our lives harder, so we use min-max intervals._
        **Be careful because the class works for any number of dimensions (takes automatically the lenght of the `min_vals`)
        so make sure that the tuples have the right size before making an object.**
        Args:
            min_vals (tuple): The minimum values.
            max_vals (tuple): The maximum values.
        """
        # check if the sizes are correct, so we don't get an IndexError later in the for loop
        if len(min_vals) != len(max_vals):
            raise DimensionMismatchError
            
        # we have to check that min < max otherwise something has gone wrong (probably)
        for i in range (0,len(min_vals)):
            if min_vals[i] > max_vals[i]:
                raise MinMaxError(f"Action blocked. Reason: min_vals[{i}]>max_vals[{i}] (cannot have minimum larger than maximum)!")
        self.min_vals = tuple(min_vals)
        self.max_vals = tuple(max_vals)
        self.D = len(min_vals)
        
    def __repr__(self):
        return f"Rect({self.min_vals=}, {self.max_vals=}, {self.D=})"
    
    # Removed for now. __eq__ is good if we want comparisons but it is not hashable (cannot hash keys), 
    # so I want to see our main first and decide if it is actually useful before uncommenting it
    # def __eq__(self, other):
    #     if self.D != other.D: return False
    #     for min1, min2, max1, max2 in zip(self.min_vals, other.min_vals, self.max_vals, other.max_vals):
    #         if min1!=min2 or max1!=max2: return False
    #     return True
       
        
    def is_point(self) -> bool:
        return self.min_vals==self.max_vals   
    
    def volume(self) -> float:
        """The volume of a D-dimentional rectangles is the product of all its lengths. (Here, the length is max-min.)"""
        return prod(M-m for m, M in zip(self.min_vals, self.max_vals))
    
    def contains(self, other) -> bool:
        if self.D != other.D:
            raise DimensionMismatchError
        for min1, min2, max1, max2 in zip(self.min_vals, other.min_vals, self.max_vals, other.max_vals):
            if not (min1<=min2 and max1>=max2): return False
        return True
    
    def contains_point(self, point:tuple) -> bool:
        if len(point) != self.D:
            raise DimensionMismatchError
        for minr, maxr, p in zip(self.min_vals, self.max_vals, point):
            if not minr<=p<=maxr: return False
        return True
    
    def mbr(self, other):
        """_This function tries to find the smallest rectangle that contains both [self] and [other]._"""
        if self.D != other.D: raise DimensionMismatchError
        return Rect (
            tuple(min(min1, min2) for min1, min2, in zip(self.min_vals, other.min_vals)),
            tuple(max(max1, max2) for max1, max2 in zip(self.max_vals, other.max_vals)),
        )
    
    def margin(self):
        return sum((maxs - mins) for maxs, mins in zip(self.max_vals, self.min_vals))
    
    def enlargement_cost(self, other):
        if self.D != other.D: raise DimensionMismatchError
        # TODO: the temp creation of a new Rect may make it slow, in the future maybe change it to manually calculate volume instead
        return self.mbr(other).volume() - self.volume()
    
    def intersects(self, other) -> bool:
        """Two rectangles DON'T intersect when there is at least one dimention in which one shape ends before the other starts."""
        if self.D != other.D: raise DimensionMismatchError
        for min1, min2, max1, max2 in zip(self.min_vals, other.min_vals, self.max_vals, other.max_vals):
            if min1>max2 or min2>max1: return False
        return True
    
    def min_dist(self, point:tuple) -> float:
        """For KNN. Euclidean distance from the point to the closest point of the rectangle (0 if inside).
        Uses hypot instead of summing squares in a float: with Time ~1e9 the squares reach ~1e18 and
        the small dimensions (score, helpfulness) would be rounded away."""
        if len(point) != self.D: raise DimensionMismatchError
        diffs = []
        for mins, maxs, p in zip(self.min_vals, self.max_vals, point):
            if p < mins: diffs.append(mins - p)
            elif p > maxs: diffs.append(p - maxs)
            # otherwise, it is between and the distance in that dimension is 0
        return hypot(*diffs)   # hypot() with no arguments returns 0.0
            
        
class DimensionMismatchError(Exception):
    """Raised when we try to do rectangle operations but the rectangles have different dimensions."""
    def __init__(self):
        super().__init__("Action blocked. Reason: dimensions are different to each other.")
        
class MinMaxError(Exception):
    """Raised when the mins are bigger than the maxs"""
    def __init__(self, msg):
        super().__init__(msg)

def rect_from_point(point:tuple) -> Rect:
    return Rect(point, point)




# # Tests ahead! 
# # [test]: correct Rect creation
# rect1 = Rect((0,1), (2,2))
# rect2 = Rect((0,2), (0,3))
# # [test]: rect_from_point() works
# rect3 = rect_from_point((1,1.5))
# rect4 = rect_from_point((1,0))
# # [test]: check intersects() function
# print(rect1.intersects(rect2)) # True
# print(rect1.intersects(rect4)) # False
# # [test]: check if contains_point() works
# print(rect1.contains_point((0,1.5))) # True
# print(rect2.contains_point((0,1.5))) # False
# # [test]: mbr() works
# print(rect1.mbr(rect3)) # rect3 is in rect1, we end up with just rect1
# print(rect1.mbr(rect2)) # this should be the same as the one below (rect1 U rect2 should be same as rect2 U rect1)
# print(rect2.mbr(rect1)) # this is the same as the one above :)
# # [test]: minimum distances works
# print(rect1.min_dist(rect3.min_vals)) # should be 0.0, rect1 contains rect3
# print(rect1.min_dist((1,4))) # should be 2.0, this point is 2 to the right of rect1