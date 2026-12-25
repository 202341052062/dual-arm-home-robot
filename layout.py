"""Change reference layout while keeping the same plane and checkpoints."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / 'dual-arm'))
from calibration import evaluate


def plane(x, y):
    return 10 + .2 * x, 20 + .6 * y


def trial(height, pixel_shift=1):
    """Perturb only the recorded y coordinate of the third reference."""
    points = [(0, 0, *plane(0, 0)), (100, 0, *plane(100, 0)),
              (0, height + pixel_shift, *plane(0, height))]
    checkpoints = [(x, y, *plane(x, y)) for x, y in ((20, 1), (40, 2), (10, 4))]
    return evaluate(points, checkpoints)


if __name__ == '__main__':
    print('固定同一模拟工作平面与三个检查点，只改变参考点布局和第三点的纵坐标误差。')
    for height in (100, 5):
        for shift in (0, 1):
            err = trial(height, shift)
            print(f'参考高度 {height:3} px，标记偏移 +{shift} px，'
                  f'均方根偏差 {err.rms:.4f} mm，最大偏差 {err.maximum:.4f} mm')
