import unittest

from web.server import brackets, scheduler, use

EXAMPLE = {"tasks": [["A", 5], ["B", 3], ["C", 1], ["D", 4]], "quantum": 2}


class TestServer(unittest.TestCase):

    def setUp(self):
        use("stack", "clear", {})
        use("queue", "clear", {})

    def test_stack_operations(self):
        use("stack", "push", {"value": "A"})
        data = use("stack", "push", {"value": "B"})
        self.assertEqual(data["items"], ["B", "A"])
        self.assertEqual(use("stack", "pop", {})["result"], "B")

    def test_queue_operations(self):
        use("queue", "push", {"value": "A"})
        use("queue", "push", {"value": "B"})
        self.assertEqual(use("queue", "pop", {})["result"], "A")

    def test_empty_error(self):
        data = use("stack", "pop", {})
        self.assertFalse(data["ok"])
        self.assertEqual(data["error_type"], "EmptyStackError")

    def test_push_needs_value(self):
        with self.assertRaises(ValueError):
            use("stack", "push", {"value": "  "})

    def test_brackets(self):
        data = brackets({"text": "(]"})
        self.assertFalse(data["balanced"])
        self.assertEqual(data["position"], 1)
        self.assertEqual(data["steps"][0]["stack"], [("(", 0)])

    def test_scheduler(self):
        data = scheduler(EXAMPLE)
        self.assertEqual(data["average_waiting"], 6.75)
        self.assertEqual(data["steps"][0]["queue"], [("B", 3), ("C", 1), ("D", 4), ("A", 3)])
        self.assertTrue(data["steps"][2]["done"])

    def test_scheduler_validation(self):
        for body in [{"tasks": [], "quantum": 2}, {"tasks": [["A", "5"]], "quantum": 2},
                     {"tasks": [["A", 5]], "quantum": "2"}, {"tasks": [["A", 5]], "quantum": 0}]:
            with self.subTest(body=body):
                with self.assertRaises(ValueError):
                    scheduler(body)


if __name__ == "__main__":
    unittest.main()
