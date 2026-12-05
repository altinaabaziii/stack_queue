"""Queue (FIFO) me listë të lidhur. Autore: Blenda Abazi"""

from structures.node import Node


class EmptyQueueError(Exception):
    pass


class Queue:
    def __init__(self):
        self._head = None
        self._tail = None
        self._size = 0

    def push(self, value):
        """Shton në fund (te tail). O(1)"""
        node = Node(value)
        if self._tail is None:
            self._head = node
        else:
            self._tail.next = node
        self._tail = node
        self._size += 1

    def pop(self):
        """Heq dhe kthen elementin e parë (te head). O(1)"""
        if self.is_empty():
            raise EmptyQueueError("Queue-ja është bosh")
        node = self._head
        self._head = node.next
        if self._head is None:
            self._tail = None
        self._size -= 1
        return node.value

    def peek(self):
        """Kthen elementin e parë pa e hequr. O(1)"""
        if self.is_empty():
            raise EmptyQueueError("Queue-ja është bosh")
        return self._head.value

    def is_empty(self):
        return self._head is None

    def __len__(self):
        return self._size

    def __iter__(self):
        """Kalon nga head te tail."""
        node = self._head
        while node is not None:
            yield node.value
            node = node.next
