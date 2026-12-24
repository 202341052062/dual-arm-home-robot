import unittest
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent / "dual-arm"))
from calibration import fit


class ProjectTests(unittest.TestCase):
    def test_transform(self):
        project = fit([(0,0,10,20),(100,0,30,20),(0,50,10,50)])
        self.assertEqual(project(25,25), (15,35))
        self.assertRaises(ValueError, project, 100,50)
        self.assertRaises(ValueError, fit, [(0,0,0,0)]*3)

    def test_transform_huge_finite_values(self):
        # Finite inputs can still overflow when subtracting two coordinates.
        project = fit([(0, 0, -1e308, 0), (1, 0, 1e308, 0), (0, 1, 0, 1)])
        with self.assertRaises(ValueError):
            project(.5, .25)

    def test_calibration_scale_and_order(self):
        from itertools import permutations
        for scale in (1e-6, 1, 1e6):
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
