import unittest

from evaluate import Counts, MODELS, metrics


class TestEvaluation(unittest.TestCase):
    def test_common_population(self):
        for counts in MODELS.values():
            result = metrics(counts)
            self.assertEqual((result["days"], result["events"]), (345, 56))

    def test_ensemble(self):
        r = metrics(MODELS["With ensemble"])
        self.assertEqual(r["alerts"], 47)
        self.assertAlmostEqual(r["precision"], 39 / 47)
        self.assertAlmostEqual(r["recall"], 39 / 56)

    def test_before_ensemble(self):
        r = metrics(MODELS["Before ensemble"])
        self.assertAlmostEqual(r["precision"], 42 / 51)
        self.assertAlmostEqual(r["recall"], 42 / 56)

    def test_no_alerts(self):
        r = metrics(Counts(0, 0, 3, 9))
        self.assertIsNone(r["precision"])
        self.assertEqual(r["recall"], 0)

    def test_no_events(self):
        self.assertIsNone(metrics(Counts(0, 2, 0, 3))["recall"])

    def test_invalid_count(self):
        with self.assertRaises(ValueError):
            metrics(Counts(1, -1, 0, 3))


if __name__ == "__main__":
    unittest.main()
