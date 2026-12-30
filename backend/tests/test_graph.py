import unittest

from app.agents.graph import build


class GraphTests(unittest.TestCase):
    def test_failure_does_not_stop_pipeline(self):
        ran = []

        def boom():
            raise RuntimeError("x")

        graph = build([("a", boom), ("b", lambda: ran.append("b"))], lambda *args: None)
        self.assertEqual(graph.invoke({"failed": []})["failed"], ["a"])
        self.assertEqual(ran, ["b"])


if __name__ == "__main__":
    unittest.main()
