import unittest

from structures.stack import EmptyStackError, Stack


class TestStack(unittest.TestCase):

    def test_new_stack_is_empty(self):
        s = Stack()
        self.assertTrue(s.is_empty())
        self.assertEqual(len(s), 0)

    def test_pop_is_lifo(self):
        s = Stack()
        for x in [1, 2, 3]:
            s.push(x)
        self.assertEqual([s.pop(), s.pop(), s.pop()], [3, 2, 1])
        self.assertTrue(s.is_empty())

    def test_peek_does_not_remove(self):
        s = Stack()
        s.push(1)
        s.push(2)
        self.assertEqual(s.peek(), 2)
        self.assertEqual(len(s), 2)

    def test_empty_raises(self):
        with self.assertRaises(EmptyStackError):
            Stack().pop()
        with self.assertRaises(EmptyStackError):
            Stack().peek()

    def test_iter_from_top(self):
        s = Stack()
        for x in "abc":
            s.push(x)
        self.assertEqual(list(s), ["c", "b", "a"])


if __name__ == "__main__":
    unittest.main()
