"""Stack (LIFO) me listë të lidhur. Autore: Altina Abazi"""

from structures.node import Node


class EmptyStackError(Exception):
    pass


class Stack:
    def __init__(self):
        self._top = None
        self._size = 0

    def push(self, value):
        """Shton në majë. O(1)"""
        self._top = Node(value, self._top)
        self._size += 1

    def pop(self):
        """Heq dhe kthen elementin në majë. O(1)"""
        if self.is_empty():
            raise EmptyStackError("Stack-u është bosh")
        node = self._top
        self._top = node.next
        self._size -= 1
        return node.value

    def peek(self):
        """Kthen elementin në majë pa e hequr. O(1)"""
        if self.is_empty():
            raise EmptyStackError("Stack-u është bosh")
        return self._top.value

    def is_empty(self):
        return self._top is None

    def __len__(self):
        return self._size

    def __iter__(self):
        """Kalon nga maja poshtë."""
        node = self._top
        while node is not None:
            yield node.value
            node = node.next
