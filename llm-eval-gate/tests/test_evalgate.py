import pathlib, sys, unittest
sys.path.insert(0, str(pathlib.Path(__file__).parents[1] / "src"))
from evalgate import Case, run_eval, decide

CASES = [Case("greet", "hi", "hello"), Case("total", "sum", "42", "exact")]

class EvalGateTest(unittest.TestCase):
    def test_scoring_modes(self):
        out = run_eval(CASES, lambda i: "Hello there" if i == "hi" else "42")
        self.assertEqual(out["rate"], 1.0)
    def test_partial_failure(self):
        out = run_eval(CASES, lambda i: "nope")
        self.assertEqual(out["passed"], 0)
    def test_decide_ship_hold_rollback(self):
        self.assertEqual(decide(0.95, 0.97), "ship")
        self.assertEqual(decide(0.95, 0.80), "hold:below-floor")
        self.assertEqual(decide(0.99, 0.95), "rollback:regression")

if __name__ == "__main__":
    unittest.main()
