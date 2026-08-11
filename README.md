# 智能伙伴——老年人智能陪伴机器人

面向居家养老场景的智能陪伴机器人视觉安全子系统。整体产品围绕智能对话、老年人跌倒检测和门外陌生人预警展开；本仓库重点实现基于 YOLOv7 的跌倒检测、百度人脸库访客比对，以及 ROS 语音告警接口。

![Python](https://img.shields.io/badge/Python-3.8+-3776AB?logo=python&logoColor=white)
![PyTorch](https://img.shields.io/badge/PyTorch-YOLOv7-EE4C2C?logo=pytorch&logoColor=white)
![ROS](https://img.shields.io/badge/ROS-robotics-22314E?logo=ros&logoColor=white)
![License](https://img.shields.io/badge/License-GPL--3.0-blue)

## 项目背景

老年人居家生活可能面临孤独、跌倒后无法及时求助，以及无法确认门外访客身份等问题。“智能伙伴”计划将自然语言交互和计算机视觉安全能力整合进机器人，为老年人提供陪伴与辅助提醒。

本仓库是项目的视觉安全部分：

- **跌倒检测**：使用 YOLOv7 识别 `fall` / `notfallen` 状态，并通过 ROS 发布提示。
- **陌生人预警**：将经过授权的家人、朋友和照护人员录入人脸库，通过 API 判断门外访客是否属于已知人员。
- **智能对话背景**：智能对话属于整体机器人规划，本仓库不包含对话模型实现。

## 系统结构

```mermaid
flowchart TB
    A[老年人智能陪伴机器人] --> B[智能对话]
    A --> C[视觉安全子系统]

    C --> D[室内 OpenNI 摄像头]
    D --> E[YOLOv7 跌倒检测]
    E --> F{老人状态}
    F -->|fall| G[ROS 跌倒告警]
    F -->|notfallen| H[正常状态]

    C --> I[门外摄像头图像]
    I --> J[百度人脸搜索 API]
    K[已授权亲友人脸库] --> J
    J --> L{访客状态}
    L -->|known| M[播报已知访客]
    L -->|stranger| N[陌生人谨慎开门告警]
    L -->|unavailable| O[服务不可用安全提示]
```

## 核心功能

- YOLOv7 跌倒状态二分类检测。
- OpenNI 深度摄像头彩色流读取。
- ROS `cmd_vel` 机器人移动控制接口。
- ROS `speak` 跌倒与访客安全提示接口。
- 百度人脸搜索 API 的已知访客、陌生人和服务不可用三态判定。
- 训练、预测、VOC 标注转换和 mAP 评估脚本。

## 目录结构

```text
.
├── robot_fall_detection.py   # ROS + OpenNI 跌倒检测入口
├── face_recognition.py       # 人脸 API 调用与访客三态判定
├── visitor_monitor.py        # 访客消息格式化与可选 ROS 播报
├── predict.py                # 原始预测入口
├── yolo.py                   # YOLOv7 推理封装
├── train.py                  # 模型训练
├── get_map.py                # 模型评估
├── nets/                     # 网络结构
├── utils/                    # 数据、训练与评估工具
├── utils_coco/               # COCO 辅助工具
└── model_data/               # 类别与锚框配置
```

## 环境准备

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

跌倒检测入口还依赖以下系统环境，需要根据机器人硬件平台单独安装：

- ROS（包含 `rospy`、`geometry_msgs` 和 `std_msgs`）
- OpenNI2 Python 绑定与兼容深度摄像头
- 可访问的机器人底盘控制和语音播报节点

## 跌倒检测模型

原项目权重 `best_epoch_weights111.pth` 约 149 MB，超过 GitHub 普通文件的 100 MB 限制，因此未收录。请将训练好的权重放到：

```text
model_data/best_epoch_weights111.pth
```

类别配置为：

```text
fall
notfallen
```

准备好 ROS、OpenNI 和权重后运行：

```bash
python robot_fall_detection.py
```

## 陌生人检测设计

### 1. 建立已知人员库

在百度人脸库中创建专用用户组，只录入已经获得授权的人员，例如老人的家人、朋友和照护人员。仓库不保存人脸照片、生物特征模板或人员名单。

### 2. 配置 API

真实凭据必须通过环境变量提供，不得写入源码：

```bash
export BAIDU_FACE_APP_ID="your-app-id"
export BAIDU_FACE_API_KEY="your-api-key"
export BAIDU_FACE_SECRET_KEY="your-secret-key"
export BAIDU_FACE_GROUP_ID="elderly-known-visitors"
export BAIDU_FACE_SCORE_THRESHOLD="90"
```

匹配阈值默认为 `90`。较高阈值可降低陌生人被误认为已知人员的风险，可根据实际采集条件调整。

### 3. 判定状态

| 状态 | 含义 | 播报内容 |
| --- | --- | --- |
| `known` | 最佳匹配分数达到阈值 | 识别到已知访客 |
| `stranger` | API 成功，但没有匹配人员达到阈值 | 检测到陌生人，请谨慎开门 |
| `unavailable` | 配置、图片、网络、API 或响应异常 | 识别服务暂不可用，请谨慎开门 |

API 故障不会被误报为已知访客，也不会被当作已经确认的陌生人。

### 4. Python 调用

仅获取结构化结果：

```python
from face_recognition import check_visitor

result = check_visitor("path/to/visitor.jpg")
print(result["status"])
```

生成提示并发布到已有 ROS `speak` 话题：

```python
import rospy
from std_msgs.msg import String

from visitor_monitor import detect_and_announce

rospy.init_node("visitor_monitor")
publisher = rospy.Publisher("speak", String, queue_size=1)
result = detect_and_announce("path/to/visitor.jpg", publisher=publisher)
print(result["message"])
```

## ROS 接口

| 话题 | 类型 | 用途 |
| --- | --- | --- |
| `cmd_vel` | `geometry_msgs/Twist` | 机器人移动控制 |
| `speak` | `std_msgs/String` | 跌倒检测与访客安全提示 |

## 隐私与安全边界

- 录入人脸库前应取得本人同意，并限制人脸库访问权限。
- 人脸照片、生物特征和 API 凭据不得上传到 GitHub。
- 避免在公开日志中记录完整 API 响应或敏感身份信息。
- 陌生人检测是辅助提醒功能，不应成为是否开门的唯一依据。
- 原压缩包曾包含明文 API 凭据；公开仓库已移除，旧凭据应在控制台停用或轮换。

## 数据与训练

训练脚本沿用 VOC 数据格式。数据集、日志、权重和评估输出均被 `.gitignore` 排除，避免将大文件或个人数据误提交到公开仓库。

## 项目来源与许可

YOLOv7 PyTorch 主体代码基于 [bubbliiiing/yolov7-pytorch](https://github.com/bubbliiiing/yolov7-pytorch)，其实现参考 [WongKinYiu/yolov7](https://github.com/WongKinYiu/yolov7)。本仓库在此基础上加入了跌倒类别配置、OpenNI 摄像头、ROS 机器人控制和访客安全提醒逻辑。

项目按 [GNU GPL-3.0](LICENSE) 许可发布。发布衍生版本时请保留许可证和上游署名。

## 发布说明

本次整理仅进行了静态结构、敏感信息、配置和文件大小检查，未调用人脸 API，未访问摄像头、ROS 或机器人硬件，也未运行、训练或编译项目。
