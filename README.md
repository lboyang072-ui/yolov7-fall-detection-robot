# YOLOv7 Fall Detection Robot

基于 YOLOv7、ROS 与 OpenNI 深度摄像头的跌倒检测机器人原型。系统从摄像头读取画面，识别 `fall` / `notfallen` 状态，并通过 ROS 话题发布移动控制与语音提示消息。

![Python](https://img.shields.io/badge/Python-3.8+-3776AB?logo=python&logoColor=white)
![PyTorch](https://img.shields.io/badge/PyTorch-YOLOv7-EE4C2C?logo=pytorch&logoColor=white)
![ROS](https://img.shields.io/badge/ROS-robotics-22314E?logo=ros&logoColor=white)
![License](https://img.shields.io/badge/License-GPL--3.0-blue)

## 项目概览

```mermaid
flowchart LR
    A[OpenNI 深度摄像头] --> B[图像预处理]
    B --> C[YOLOv7 跌倒检测]
    C --> D{检测结果}
    D -->|fall| E[ROS 语音告警]
    D -->|notfallen| F[状态播报]
    G[ROS 导航控制] --> H[机器人底盘]
```

## 核心功能

- 使用 YOLOv7 对画面中的跌倒状态进行二分类检测。
- 通过 OpenNI 读取深度摄像头彩色流。
- 通过 ROS `cmd_vel` 发布机器人移动指令。
- 通过 ROS `speak` 发布检测结果，便于接入语音模块。
- 提供训练、预测、数据标注转换与 mAP 评估脚本。
- 可选接入百度人脸识别；凭据仅从环境变量读取。

## 目录结构

```text
.
├── robot_fall_detection.py   # ROS + OpenNI 跌倒检测入口
├── predict.py                # 原始预测入口
├── face_recognition.py       # 可选的人脸识别示例（环境变量配置）
├── yolo.py                   # YOLOv7 推理封装
├── train.py                  # 模型训练
├── get_map.py                # 模型评估
├── nets/                     # 网络结构
├── utils/                    # 数据、训练与评估工具
├── utils_coco/               # COCO 辅助工具
└── model_data/               # 类别与锚框配置
```

## 环境准备

基础 Python 依赖：

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

机器人入口还依赖以下系统环境，需根据硬件平台单独安装：

- ROS（包含 `rospy`、`geometry_msgs`、`std_msgs`）
- OpenNI2 Python 绑定与兼容深度摄像头
- 可访问的 ROS 底盘控制和语音播报节点

## 模型权重

原压缩包中的 `best_epoch_weights111.pth` 约 149 MB，超过 GitHub 普通文件的 100 MB 限制，因此未收录在仓库中。请将训练好的权重放到：

```text
model_data/best_epoch_weights111.pth
```

类别文件已经配置为：

```text
fall
notfallen
```

## 使用方式

准备好 ROS、OpenNI 和模型权重后运行：

```bash
python robot_fall_detection.py
```

默认使用 OpenNI 摄像头，并向以下 ROS 话题发布消息：

| 话题 | 类型 | 用途 |
| --- | --- | --- |
| `cmd_vel` | `geometry_msgs/Twist` | 机器人移动控制 |
| `speak` | `std_msgs/String` | 跌倒检测结果播报 |

## 可选：人脸识别配置

复制 `.env.example` 中的变量名称到你的运行环境，不要把真实密钥提交到仓库：

```bash
export BAIDU_FACE_APP_ID="your-app-id"
export BAIDU_FACE_API_KEY="your-api-key"
export BAIDU_FACE_SECRET_KEY="your-secret-key"
export BAIDU_FACE_GROUP_ID="test"
```

然后在 Python 中调用：

```python
from face_recognition import recognize

result = recognize("path/to/face.jpg")
print(result)
```

> 安全提示：原压缩包曾包含明文 API 凭据。公开仓库版本已经移除；建议在百度智能云控制台立即停用或轮换旧凭据。

## 数据与训练

训练脚本沿用 VOC 数据格式。数据集、训练日志、权重和评估输出均被 `.gitignore` 排除，避免将大文件或个人数据误提交到公开仓库。

## 项目来源与许可

YOLOv7 PyTorch 主体代码基于 [bubbliiiing/yolov7-pytorch](https://github.com/bubbliiiing/yolov7-pytorch)，其实现参考 [WongKinYiu/yolov7](https://github.com/WongKinYiu/yolov7)。本仓库在此基础上加入了跌倒类别配置、OpenNI 摄像头接入及 ROS 机器人控制逻辑。

项目按 [GNU GPL-3.0](LICENSE) 许可发布。发布衍生版本时请保留许可证和上游署名。

## 发布说明

本次整理仅进行了静态结构、敏感信息与文件大小检查，未在 ROS 或机器人硬件环境中运行、训练或编译。
