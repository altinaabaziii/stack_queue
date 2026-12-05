from structures.node import Node


class EmptyStackError(Exception):
    """Ngritet kur thirret pop ose peek në Stack bosh."""


class Stack:
    def __init__(self):
        """Krijon Stack bosh: _top tregon nyjen në top."""
        self._top = None
        self._size = 0

    def push(self, value):
        """Krijon nyje të re që tregon te top-i i vjetër dhe e bën top. O(1)"""
        self._top = Node(value, self._top)
        self._size += 1

    def pop(self):
        """Heq dhe kthen elementin në top; top-i bëhet nyja tjetër. O(1)"""
        if self.is_empty():
            raise EmptyStackError("Stack-u është bosh")
        node = self._top
        self._top = node.next
        self._size -= 1
        return node.value

    def peek(self):
        """Kthen elementin në top pa e hequr. O(1)"""
        if self.is_empty():
            raise EmptyStackError("Stack-u është bosh")
        return self._top.value

    def is_empty(self):
        """Kthen True nëse nuk ka nyje në top. O(1)"""
        return self._top is None

    def __len__(self):
        """Thirret nga len(stack): kthen numrin e elementeve. O(1)"""
        return self._size

    def __iter__(self):
        """Thirret nga for dhe list(stack): kalon nga top-i poshtë. O(n)"""
        node = self._top
        while node is not None:
            yield node.value
            node = node.next
