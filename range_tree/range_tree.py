
class TreeNode:
    def __init__(self, data, other_ds=None, parent=None):
        self.other_ds = list(other_ds) if other_ds is not None else []
        self.data = data
        self.left = None
        self.right = None
        self.parent = parent

    def insert(self, data):
        if data < self.data:
            if self.left is None:
                self.left = TreeNode(data, parent=self)
            else:
                self.left.insert(data)
        elif data > self.data:
            if self.right is None:
                self.right = TreeNode(data, parent=self)
            else:
                self.right.insert(data)
        
    def search(self, data):
        if self.data == data:
            return self
        child = self.left if data < self.data else self.right
        if child is None:
            return None  # not found
        return child.search(data)

    def _replace_in_parent(self, new):
        """Make self's parent point at `new` instead of self."""
        if self.parent is not None:
            if self.parent.left is self:
                self.parent.left = new
            else:
                self.parent.right = new
        if new is not None:
            new.parent = self.parent

    def delete(self):
        """Remove this node from its tree, relinking neighbours.
        Returns the node that took its place (or None)."""
        if self.left is not None and self.right is not None:
            # Two children: splice in the in-order successor node itself
            succ = self.right
            while succ.left is not None:
                succ = succ.left

            if succ.parent is not self:
                succ._replace_in_parent(succ.right)
                succ.right = self.right
                succ.right.parent = succ

            succ.left = self.left
            succ.left.parent = succ
            self._replace_in_parent(succ)
            replacement = succ
        else:
            replacement = self.left if self.left is not None else self.right
            self._replace_in_parent(replacement)

        # Fully detach the removed node
        self.parent = self.left = self.right = None
        return replacement


