# 双剑合“臂”家庭机器人 · 从画面中的一个点到机械臂工作平面

[![Offline checks](https://github.com/202341052062/dual-arm-home-robot/actions/workflows/check.yml/badge.svg)](https://github.com/202341052062/dual-arm-home-robot/actions/workflows/check.yml)　[项目图片与介绍](https://wangnan-robotics.partedtomato.chatgpt.site/#project-dual-arm) · [全部项目](https://github.com/202341052062/robotics-portfolio)

**省级大创主持人**　ESP32 / K210 视觉 / PWM 舵机 / 平面标定

把物品抓取和地面清洁装进同一台家庭机器人。用户可以发出语音或遥控指令，让机械臂定位物品、夹取或辅助清扫。

我负责主控固件、舵机控制与整机联调。公开仓库提供固定高度的坐标映射示例，演示如何把像素位置换算到工作平面。

## 本地演示

在仓库根目录使用 Python 3.10 或以上版本，仅依赖标准库。

```sh
python -B demo.py
```

像素点 (25, 25) 映射到平面点 (15, 35)。示例会拒绝三角形外的 (100, 50)。

[坐标映射](dual-arm/calibration.py) · [退化与越界测试](test_cases.py) · [实现说明与实验边界](dual-arm/README.md)

运行 `python -B verify.py` 即可完成所有测试与演示。

## 原型与设计

K210 识别目标并发送画面坐标，ESP32 接收指令，用 PWM 信号驱动机械臂各关节。尾部清洁模组与机械臂配合处理地面杂物。

<table>
<tr><td width="50%" valign="top"><img alt="整机正面" src="images/dual-arm.webp" width="400"><br><b>整机正面</b><br>两只机械臂分布在机身两侧，中间留出放置和转移物品的空间。</td><td width="50%" valign="top"><img alt="机械臂模型" src="images/dual-arm-2.webp" width="400"><br><b>机械臂模型</b><br>从底座到腕部，舵机带动不同关节，把末端夹爪送到指定位置。</td></tr>
<tr><td width="50%" valign="top"><img alt="夹爪细节" src="images/dual-arm-3.webp" width="400"><br><b>夹爪细节</b><br>末端的连杆带动夹爪开合，夹持动作与手臂移动分开控制。</td><td width="50%" valign="top"><img alt="视觉定位" src="images/dual-arm-4.webp" width="400"><br><b>视觉定位</b><br>识别画面中的目标框，为主控提供待抓取物品的位置线索。</td></tr>
<tr><td width="50%" valign="top"><img alt="抓取演示" src="images/dual-arm-5.webp" width="400"><br><b>抓取演示</b><br>末端夹爪夹持杯沿，手臂调整高度和位置。</td><td width="50%" valign="top"><img alt="辅助清洁" src="images/dual-arm-6.webp" width="400"><br><b>辅助清洁</b><br>机械臂带动清洁附件接触地面，配合尾部吸尘模组。</td></tr>
</table>

2025 年中国高校智能机器人创意大赛全国二等奖（团队），省级大创已结题。

程序使用合成输入验证局部逻辑，实际设备效果需要单独测试。图中的原型由项目团队完成，作品集整理阶段补充了演示和测试。
