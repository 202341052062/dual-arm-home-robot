import unittest
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent / "dual-arm"))
from calibration import evaluate, fit


class ProjectTests(unittest.TestCase):
    def test_transform(self):
        project = fit([(0,0,10,20),(100,0,30,20),(0,50,10,50)])
        self.assertEqual(project(25,25), (15,35))
        self.assertRaises(ValueError, project, 100,50)
        self.assertRaises(ValueError, fit, [(0,0,0,0)]*3)

    def test_transform_huge_finite_values(self):
        # Finite inputs can still overflow when subtracting two coordinates.
        with self.assertRaises(ValueError):
            fit([(0, 0, -1e308, 0), (1, 0, 1e308, 0), (0, 1, 0, 1)])
        project = fit([(0, 0, 0, 0), (1e-180, 0, 1, 0), (0, 1e-180, 0, 1)])
        with self.assertRaises(ValueError):
            project(1e308, .25)

    def test_calibration_scale_and_order(self):
        from itertools import permutations
        for scale in (1e-180, 1e-6, 1, 1e6, 1e180):
            pts = [(0, 0, 0, 0), (scale, 0, 20, 0), (0, scale, 0, 40)]
            for seq in permutations(pts):
                u, v = fit(seq)(scale / 4, scale / 2)
                self.assertAlmostEqual(u, 5)
                self.assertAlmostEqual(v, 20)

    def test_almost_collinear_triangle(self):
        with self.assertRaises(ValueError):
            fit([(0, 0, 0, 0), (1e6, 0, 2, 0), (5e5, 1e-5, 1, 1)])

    def test_invalid_alignment(self):
        nan = float('nan')
        pairs = [(0,0,0,0), (3,0,3,0), (0,3,0,3)]
        self.assertRaises(ValueError, fit(pairs), nan, 0)
        self.assertRaises(ValueError, fit, [(0,nan,1,0), *pairs[1:]])


    def test_collapsed_work_surface(self):
        with self.assertRaises(ValueError):
            fit([(0, 0, 1, 1), (1, 0, 2, 2), (0, 1, 3, 3)])


class CheckpointTests(unittest.TestCase):
    refs = [(0, 0, 10, 20), (100, 0, 30, 20), (0, 50, 10, 50)]

    def test_known_distances_and_worst_pixel(self):
        checks = [(25, 25, 15, 35), (50, 10, 23, 30)]
        stats = evaluate(iter(self.refs), iter(checks))
        self.assertEqual((stats.count, stats.worst_pixel), (2, (50, 10)))
        self.assertAlmostEqual(stats.mean, 2.5)
        self.assertAlmostEqual(stats.rms, (25 / 2) ** .5)
        self.assertAlmostEqual(stats.maximum, 5)

    def test_zero_and_large_distances(self):
        self.assertEqual(evaluate(self.refs, [(25, 25, 15, 35)]).rms, 0)
        self.assertEqual(evaluate(self.refs, [(25, 25, 1e200, 35)]).rms, 1e200)

    def test_reject_empty_reused_or_invalid_checks(self):
        for rows in ([], [(0, 0, 9, 9)], [(25, 25, 15, 35)] * 2,
                     [(50, 50, 15, 35)], [(25, 25, float('nan'), 20)]):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                evaluate(self.refs, rows)
