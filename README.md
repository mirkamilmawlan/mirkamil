# 摄像头实时 ASCII（矩阵风格）

用 MacBook 摄像头采集画面，在 OpenCV 窗口中以**黑底、绿色字符**实时显示，类似终端/《黑客帝国》矩阵雨的可读版本。

## 环境要求

- macOS
- Python 3.9+（推荐 3.10 或更新）
- 摄像头权限（见下文）

## 安装

在项目目录下执行：

```bash
cd /Users/mirkamil/Desktop/fuck
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

> 使用 `opencv-python` 以便 `cv2.imshow` 能弹出窗口。若你只用无界面环境，可改用 `opencv-python-headless`，但本程序需要窗口显示，请保持 `opencv-python`。

## 运行

```bash
source .venv/bin/activate
python main.py
```

用鼠标**点击视频窗口**使其获得焦点，再使用键盘：

| 按键 | 作用 |
|------|------|
| `q` | 退出程序 |
| `+` 或 `=` | 提高密度（列数增加，细节更多，略更耗性能） |
| `-` | 降低密度 |
| `m` | 在「矩阵风格字符（0、1、M、@ 等）」与「较长 ASCII 渐变串」之间切换 |
| `s` | 将当前 ASCII 画面保存为 PNG，路径在 `output/` 下 |

## macOS 摄像头权限

首次运行时，系统可能弹出「是否允许访问相机」。请选择**允许**。

若未弹出或仍然黑屏/打不开：

1. 打开 **系统设置 → 隐私与安全性 → 相机**。
2. 为你实际运行 Python 的 App 打开开关，例如 **终端（Terminal）**、**iTerm** 或 **Cursor**（取决于你在哪条命令里执行 `python main.py`）。
3. 完全退出该 App 后重新打开，再运行一次 `python main.py`。

若 `VideoCapture(0)` 失败，可尝试将 `main.py` 里 `open_camera(0)` 改为 `open_camera(1)`（部分外接摄像头或虚拟设备占用索引 0）。

## 项目结构

```
.
├── main.py           # 主程序
├── requirements.txt  # 依赖
├── README.md
└── output/           # 按 s 保存的截图目录
```

## 性能说明

密度（列数）越高，每帧绘制的字符越多。若在旧款 MacBook 上卡顿，请按 `-` 降低密度。默认列数在 `main.py` 中的 `DEFAULT_COLS` 可修改。

## 许可证

仅供学习使用；可按需自行修改。
