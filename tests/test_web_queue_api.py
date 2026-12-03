"""Testet për API-në web të Queue-së. Ekzekutimi: python -m unittest -v"""

import io
import unittest
from contextlib import redirect_stdout

from demos.task_scheduler import round_robin
from web import queue_api

EXAMPLE = {"tasks": [["A", 5], ["B", 3], ["C", 1], ["D", 4]], "quantum": 2}


class TestQueueApi(unittest.TestCase):

    def setUp(self):
        queue_api.clear({})

    def test_push_pop_peek(self):
        queue_api.push({"value": "A"})
        status, data = queue_api.push({"value": "B"})
        self.assertEqual(status, 200)
        self.assertEqual(data["items"], ["A", "B"])  # nga head te tail

        _, data = queue_api.peek({})
        self.assertEqual(data["result"], "A")
        self.assertEqual(data["size"], 2)

        _, data = queue_api.pop({})
        self.assertTrue(data["ok"])
        self.assertEqual(data["result"], "A")  # FIFO: del i pari që hyri
        self.assertEqual(data["items"], ["B"])

    def test_pop_and_peek_empty_return_python_error(self):
        for op in (queue_api.pop, queue_api.peek):
            with self.subTest(op=op.__name__):
                status, data = op({})
                self.assertEqual(status, 200)
                self.assertFalse(data["ok"])
                self.assertEqual(data["error_type"], "EmptyQueueError")
                self.assertTrue(data["is_empty"])

    def test_push_validation(self):
        self.assertEqual(queue_api.push({})[0], 400)
        self.assertEqual(queue_api.push({"value": "   "})[0], 400)
        self.assertEqual(queue_api.push({"value": "x" * 11})[0], 400)

    def test_is_empty_and_clear(self):
        queue_api.push({"value": "A"})
        self.assertFalse(queue_api.is_empty({})[1]["result"])
        queue_api.clear({})
        self.assertTrue(queue_api.is_empty({})[1]["result"])
        self.assertEqual(queue_api.get_state({})[1]["size"], 0)


class TestSchedulerApi(unittest.TestCase):

    def test_example_steps(self):
        status, data = queue_api.scheduler(EXAMPLE)
        self.assertEqual(status, 200)
        # A0-2 B2-4 C4-5 D5-7 A7-9 B9-10 D10-12 A12-13
        self.assertEqual([(s["task"], s["start"], s["end"]) for s in data["steps"]],
                         [("A", 0, 2), ("B", 2, 4), ("C", 4, 5), ("D", 5, 7),
                          ("A", 7, 9), ("B", 9, 10), ("D", 10, 12), ("A", 12, 13)])
        # pas hapit të parë A (mbeten 3) është kthyer në fund të Queue-së
        self.assertEqual(data["steps"][0]["queue"], [["B", 3], ["C", 1], ["D", 4], ["A", 3]])
        self.assertTrue(data["steps"][2]["done"])        # C mbaroi
        self.assertEqual(data["steps"][-1]["queue"], [])

    def test_example_results(self):
        _, data = queue_api.scheduler(EXAMPLE)
        self.assertEqual([(r["name"], r["finish"], r["waiting"]) for r in data["finished"]],
                         [("C", 5, 4), ("B", 10, 7), ("D", 12, 8), ("A", 13, 8)])
        self.assertAlmostEqual(data["average_waiting"], 6.75)

    def test_validation(self):
        bad = [
            {"tasks": [], "quantum": 2},
            {"tasks": "A 5", "quantum": 2},
            {"tasks": [["A", 0]], "quantum": 2},
            {"tasks": [["A", 21]], "quantum": 2},
            {"tasks": [["A", "5"]], "quantum": 2},
            {"tasks": [["A", True]], "quantum": 2},
            {"tasks": [["", 3]], "quantum": 2},
            {"tasks": [["A", 1], ["A", 2]], "quantum": 2},
            {"tasks": [[f"T{i}", 1] for i in range(7)], "quantum": 2},
            {"tasks": [["A", 1]], "quantum": 0},
            {"tasks": [["A", 1]], "quantum": 11},
            {"tasks": [["A", 1]]},
        ]
        for body in bad:
            with self.subTest(body=body):
                self.assertEqual(queue_api.scheduler(body)[0], 400)

    def test_verbose_output_unchanged(self):
        # on_step nuk e ndryshon daljen e terminalit kur verbose=True
        out = io.StringIO()
        with redirect_stdout(out):
            round_robin([("A", 3), ("B", 1)], 2, verbose=True)
        lines = out.getvalue().splitlines()
        self.assertEqual(lines[1], "  t= 0..2   A punon 2  (mbeten 1, kthehet në fund)  ->  queue: B(1) A(1)")
        self.assertEqual(lines[2], "  t= 2..3   B punon 1  (MBAROI)  ->  queue: A(1)")


if __name__ == "__main__":
    unittest.main()
