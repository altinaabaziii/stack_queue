from structures.node import Node


class EmptyQueueError(Exception):
    """Ngritet kur thirret pop ose peek në Queue bosh."""


class Queue:
    def __init__(self):
        """Krijon Queue bosh: _head është nyja e parë, _tail e fundit."""
        self._head = None
        self._tail = None
        self._size = 0

    def push(self, value):
        """Lidh nyjen e re pas _tail dhe e bën tail të re. O(1)"""
        node = Node(value)
        if self._tail is None:
            self._head = node
        else:
            self._tail.next = node
        self._tail = node
        self._size += 1

    def pop(self):
        """Heq dhe kthen elementin te _head; head bëhet nyja tjetër. O(1)"""
        if self.is_empty():
            raise EmptyQueueError("Queue-ja është bosh")
        node = self._head
        self._head = node.next
        if self._head is None:
            self._tail = None
        self._size -= 1
        return node.value

    def peek(self):
        """Kthen elementin te _head pa e hequr. O(1)"""
        if self.is_empty():
            raise EmptyQueueError("Queue-ja është bosh")
        return self._head.value

    def is_empty(self):
        """Kthen True nëse nuk ka nyje te _head. O(1)"""
        return self._head is None

    def __len__(self):
        """Thirret nga len(queue): kthen numrin e elementeve. O(1)"""
        return self._size

    def __iter__(self):
        """Thirret nga for dhe list(queue): kalon nga head te tail. O(n)"""
        node = self._head
        while node is not None:
            yield node.value
            node = node.next
