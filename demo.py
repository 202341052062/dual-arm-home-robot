"""Synthetic calibration and separate checkpoints. No motor commands."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / 'dual-arm'))
from calibration import evaluate, fit

# Pixel x/y, then reference u/v in millimetres. All values are illustrative.
REFERENCES = [(0, 0, 10, 20), (100, 0, 30, 20), (0, 50, 10, 50)]
CHECKPOINTS = [(25, 25, 15, 35), (25, 10, 15.3, 26.4), (50, 10, 21, 26)]


def main():
    project = fit(REFERENCES)
    print('固定高度的模拟工作台，平面坐标单位为 mm。')
    for x, y, u, v in CHECKPOINTS:
        pu, pv = project(x, y)
        print(f'像素 {(x, y)} 的预测位置为 ({pu:.1f}, {pv:.1f})，模拟参考值 {(u, v)}')
    err = evaluate(REFERENCES, CHECKPOINTS)
    print(f'{err.count} 个独立检查点，平均偏差 {err.mean:.3f} mm，'
          f'均方根偏差 {err.rms:.3f} mm，最大偏差 {err.maximum:.3f} mm，'
          f'对应像素 {err.worst_pixel}。')
    try:
        project(100, 50)
    except ValueError:
        print('像素 (100, 50) 在标定区域外，拒绝推算。')
    else:
        raise AssertionError('outside point accepted')


if __name__ == '__main__':
    main()
