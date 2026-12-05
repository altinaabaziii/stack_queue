"""Testet për API-në web të Stack-ut. Ekzekutimi: python -m unittest -v"""

import unittest

from web import stack_api


class TestStackApi(unittest.TestCase):

    def setUp(self):
        stack_api.clear({})

    def test_push_pop_peek(self):
        stack_api.push({"value": "A"})
        status, data = stack_api.push({"value": "B"})
        self.assertEqual(status, 200)
        self.assertEqual(data["items"], ["B", "A"])  # nga maja poshtë

        _, data = stack_api.peek({})
        self.assertEqual(data["result"], "B")
        self.assertEqual(data["size"], 2)

        _, data = stack_api.pop({})
        self.assertTrue(data["ok"])
        self.assertEqual(data["result"], "B")
        self.assertEqual(data["items"], ["A"])

    def test_pop_empty_returns_python_error(self):
        status, data = stack_api.pop({})
        self.assertEqual(status, 200)
        self.assertFalse(data["ok"])
        self.assertEqual(data["error_type"], "EmptyStackError")

    def test_push_validation(self):
        self.assertEqual(stack_api.push({})[0], 400)
        self.assertEqual(stack_api.push({"value": "   "})[0], 400)
        self.assertEqual(stack_api.push({"value": "x" * 11})[0], 400)

    def test_is_empty_and_clear(self):
        stack_api.push({"value": "A"})
        self.assertFalse(stack_api.is_empty({})[1]["result"])
        stack_api.clear({})
        self.assertTrue(stack_api.is_empty({})[1]["result"])

    def test_brackets_steps(self):
        status, data = stack_api.brackets({"text": "([])"})
        self.assertEqual(status, 200)
        self.assertTrue(data["balanced"])
        self.assertEqual([s["action"] for s in data["steps"]], ["push", "push", "pop", "pop"])
        self.assertEqual(data["steps"][1]["stack"], [["[", 1], ["(", 0]])

    def test_brackets_error(self):
        _, data = stack_api.brackets({"text": "(]"})
        self.assertFalse(data["balanced"])
        self.assertEqual(data["position"], 1)

    def test_brackets_validation(self):
        self.assertEqual(stack_api.brackets({"text": 5})[0], 400)
        self.assertEqual(stack_api.brackets({"text": "(" * 121})[0], 400)


if __name__ == "__main__":
    unittest.main()
