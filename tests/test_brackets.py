import unittest

from demos.bracket_matching import check_brackets


class TestBrackets(unittest.TestCase):

    def test_balanced(self):
        for text in ["", "abc", "()", "{[()()]}", "f(a[0], {b: c})"]:
            with self.subTest(text=text):
                self.assertTrue(check_brackets(text)[0])

    def test_error_position(self):
        for text, position in [("a)", 1), ("(]", 1), ("([)]", 2), ("(()", 0), ("(a))", 3)]:
            with self.subTest(text=text):
                balanced, pos, _, _ = check_brackets(text)
                self.assertFalse(balanced)
                self.assertEqual(pos, position)

    def test_steps(self):
        steps = check_brackets("([])")[3]
        self.assertEqual([s[2] for s in steps], ["push", "push", "pop", "pop"])
        self.assertEqual(steps[1], (1, "[", "push", [("[", 1), ("(", 0)]))


if __name__ == "__main__":
    unittest.main()
