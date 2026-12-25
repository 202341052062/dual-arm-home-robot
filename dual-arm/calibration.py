"""Fixed-plane affine interpolation and independent checkpoint evaluation."""
from dataclasses import dataclass
from math import fsum, hypot, isfinite, sqrt


def _basis(x, y, x1, y1, x2, y2):
    # Scale before taking products. |det| is then min altitude / longest edge.
    ax, ay, bx, by = x1 - x, y1 - y, x2 - x, y2 - y
    edge = max(hypot(ax, ay), hypot(bx, by), hypot(x2 - x1, y2 - y1))
    if not isfinite(edge) or edge == 0:
        raise ValueError('invalid triangle scale')
    ax, ay, bx, by = ax / edge, ay / edge, bx / edge, by / edge
    det = ax * by - ay * bx
    if abs(det) < 1e-9:
        raise ValueError('degenerate reference triangle')
    return ax, ay, bx, by, edge, det


def fit(points):
    """Map pixels within a triangle to a nondegenerate 2-D work surface."""
    (x, y, u, v), (x1, y1, u1, v1), (x2, y2, u2, v2) = points
    if not all(map(isfinite, (x, y, u, v, x1, y1, u1, v1, x2, y2, u2, v2))):
        raise ValueError('nonfinite reference')
    ax, ay, bx, by, edge, det = _basis(x, y, x1, y1, x2, y2)
    _basis(u, v, u1, v1, u2, v2)

    def project(px, py):
        if not isfinite(px) or not isfinite(py):
            raise ValueError('nonfinite pixel')
        dx, dy = (px - x) / edge, (py - y) / edge
        a, b = (dx * by - dy * bx) / det, (ax * dy - ay * dx) / det
        weights = a, b, 1 - a - b
        if not all(map(isfinite, weights)):
            raise ValueError('nonfinite interpolation weights')
        if min(weights) < -1e-9:
            raise ValueError('outside calibrated triangle')
        target = u + a * (u1 - u) + b * (u2 - u), v + a * (v1 - v) + b * (v2 - v)
        if not all(map(isfinite, target)):
            raise ValueError('nonfinite mapped position')
        return target
    return project


@dataclass(frozen=True)
class Errors:
    count: int
    mean: float
    rms: float
    maximum: float
    worst_pixel: tuple[float, float]


def evaluate(references, checkpoints):
    """Use distinct held-out pixels. Distances share the units of the work plane."""
    references = tuple(references)
    project = fit(references)
    seen = {(x, y) for x, y, _, _ in references}
    errors = {}
    for x, y, u, v in checkpoints:
        if (x, y) in seen or (x, y) in errors:
            raise ValueError('checkpoint pixel already used')
        pu, pv = project(x, y)
        error = hypot(pu - u, pv - v)
        if not isfinite(error):
            raise ValueError('nonfinite checkpoint error')
        errors[x, y] = error
    if not errors:
        raise ValueError('at least one checkpoint is required')
    worst = max(errors, key=errors.get)
    peak = errors[worst]
    n = len(errors)
    # Normalizing by the maximum also avoids overflow when squaring errors.
    if not peak:
        return Errors(n, 0.0, 0.0, 0.0, worst)
    mean = fsum(e / peak for e in errors.values()) / n
    rms = sqrt(fsum((e / peak) ** 2 for e in errors.values()) / n)
    return Errors(n, peak * mean, peak * rms, peak, worst)
