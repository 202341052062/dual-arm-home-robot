import math
import unittest

from layout import trial


class LayoutTests(unittest.TestCase):
    def test_unperturbed_control(self):
        for height in (5, 100):
            self.assertAlmostEqual(trial(height, 0).rms, 0)

    def test_perturbation_matches_closed_form(self):
        for height in (5, 100):
            stats = trial(height)
            # The y slope becomes 0.6 * height / (height + 1).
            self.assertAlmostEqual(stats.rms, .6 * math.sqrt(7) / (height + 1))
            self.assertAlmostEqual(stats.maximum, 2.4 / (height + 1))
            self.assertEqual(stats.worst_pixel, (10, 4))

    def test_extrapolation_cannot_enter_the_comparison(self):
        with self.assertRaises(ValueError):
            trial(5, -1)
