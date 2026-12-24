"""Offline example with synthetic inputs."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent / 'dual-arm'))
from calibration import fit


def main():
    project = fit([(0, 0, 10, 20), (100, 0, 30, 20), (0, 50, 10, 50)])
    print("pixel (25, 25) -> plane", project(25, 25))
    try:
        project(100, 50)
    except ValueError as exc:
        print("pixel (100, 50) -> rejected:", exc)
    else:
        raise AssertionError("outside point accepted")


if __name__ == "__main__":
    main()
