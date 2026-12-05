import unittest

from demos.task_scheduler import parse_tasks, round_robin

EXAMPLE = [("A", 5), ("B", 3), ("C", 1), ("D", 4)]


class TestRoundRobin(unittest.TestCase):

    def test_finish_order_and_waiting(self):
        _, finished = round_robin(EXAMPLE, 2)
        self.assertEqual(finished, [
            ("C", 1, 5, 4),
            ("B", 3, 10, 7),
            ("D", 4, 12, 8),
            ("A", 5, 13, 8),
        ])

    def test_steps(self):
        steps, _ = round_robin(EXAMPLE, 2)
        self.assertEqual(steps[0], (0, 2, "A", 3, [("B", 3), ("C", 1), ("D", 4), ("A", 3)]))
        self.assertEqual(steps[-1], (12, 13, "A", 0, []))

    def test_large_quantum_is_fifo(self):
        _, finished = round_robin([("X", 3), ("Y", 1)], 10)
        self.assertEqual([f[0] for f in finished], ["X", "Y"])

    def test_invalid_values(self):
        with self.assertRaises(ValueError):
            round_robin([("A", 1)], 0)
        with self.assertRaises(ValueError):
            round_robin([("A", 0)], 2)

    def test_parse_tasks(self):
        self.assertEqual(parse_tasks("A 5, B 3"), [("A", 5), ("B", 3)])
        for bad in ["", "A", "A five", "A 5,"]:
            with self.subTest(text=bad):
                with self.assertRaises(ValueError):
                    parse_tasks(bad)


if __name__ == "__main__":
    unittest.main()
