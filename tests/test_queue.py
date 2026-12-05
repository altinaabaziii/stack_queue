import unittest

from structures.queue import EmptyQueueError, Queue


class TestQueue(unittest.TestCase):

    def test_new_queue_is_empty(self):
        q = Queue()
        self.assertTrue(q.is_empty())
        self.assertEqual(len(q), 0)

    def test_pop_is_fifo(self):
        q = Queue()
        for x in [1, 2, 3]:
            q.push(x)
        self.assertEqual([q.pop(), q.pop(), q.pop()], [1, 2, 3])
        self.assertTrue(q.is_empty())

    def test_peek_does_not_remove(self):
        q = Queue()
        q.push(1)
        q.push(2)
        self.assertEqual(q.peek(), 1)
        self.assertEqual(len(q), 2)

    def test_empty_raises(self):
        with self.assertRaises(EmptyQueueError):
            Queue().pop()
        with self.assertRaises(EmptyQueueError):
            Queue().peek()

    def test_tail_reset_when_emptied(self):
        q = Queue()
        q.push(1)
        q.pop()
        self.assertIsNone(q._tail)
        q.push(2)
        self.assertEqual(list(q), [2])

    def test_iter_from_head(self):
        q = Queue()
        for x in "abc":
            q.push(x)
        self.assertEqual(list(q), ["a", "b", "c"])


if __name__ == "__main__":
    unittest.main()
