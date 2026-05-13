#!/usr/bin/env python3
"""
实时摄像头画面 → 绿色字符矩阵风格 ASCII 艺术（OpenCV 窗口显示）。

依赖：OpenCV、NumPy（见 requirements.txt）。
退出：在焦点位于视频窗口时按 q。
"""

from __future__ import annotations

import os
import sys
import time
from datetime import datetime

import cv2
import numpy as np

# ---------------------------------------------------------------------------
# 可调参数：单元格大小（像素）。字符越“高”，行数换算时要考虑宽高比。
# ---------------------------------------------------------------------------
CELL_W = 10
CELL_H = 18
FONT = cv2.FONT_HERSHEY_SIMPLEX
FONT_SCALE = 0.45
FONT_THICKNESS = 1

# 默认列数（“密度”）：列越多画面越细，计算量越大。
DEFAULT_COLS = 88
MIN_COLS = 36
MAX_COLS = 160

# 两种字符集：按从暗到亮排列（索引 0 = 最暗）。
CHARSET_NORMAL = " .'`^\",:;Il!i><~+_-?][}{1)(|/tfjrxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@$"
CHARSET_MATRIX = " .:;|!i1l0OoMm@#%&WM"

# 输出目录（与 main.py 同级的 output 文件夹）
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(SCRIPT_DIR, "output")

WINDOW_NAME = "ASCII Webcam (Matrix Style)"


def ensure_output_dir() -> None:
    """若不存在则创建 output 目录。"""
    os.makedirs(OUTPUT_DIR, exist_ok=True)


def brightness_to_char_index(gray_value: np.ndarray, num_levels: int) -> np.ndarray:
    """
    将 0~255 的灰度值映射到 [0, num_levels-1] 的字符索引。
    gray_value: 任意形状的 uint8 数组。
    """
    # 防止 num_levels 为 1 时除零
    if num_levels <= 1:
        return np.zeros_like(gray_value, dtype=np.int32)
    scaled = gray_value.astype(np.float32) * (num_levels - 1) / 255.0
    return np.clip(np.round(scaled), 0, num_levels - 1).astype(np.int32)


def frame_to_ascii_indices(gray_small: np.ndarray, charset: str) -> np.ndarray:
    """把缩小后的灰度图转成每个格子对应的字符索引矩阵。"""
    n = len(charset)
    return brightness_to_char_index(gray_small, n)


def render_ascii_image(
    char_indices: np.ndarray,
    charset: str,
    cell_w: int,
    cell_h: int,
    matrix_shimmer: bool = True,
) -> np.ndarray:
    """
    把字符索引矩阵画成 BGR 图像：黑底、绿色字，带轻微“数码闪烁”感。
    char_indices: 形状 (rows, cols)
    """
    rows, cols = char_indices.shape
    h = rows * cell_h
    w = cols * cell_w
    # 黑色背景（BGR）
    img = np.zeros((h, w, 3), dtype=np.uint8)

    t = time.time()
    for r in range(rows):
        for c in range(cols):
            idx = int(char_indices[r, c])
            ch = charset[idx]
            x = c * cell_w + 1
            # putText 的 y 是基线位置，略向下偏移以在单元格内垂直居中
            y = (r + 1) * cell_h - 4

            # 轻微亮度波动，营造矩阵雨/终端感（仍保持可读）
            if matrix_shimmer:
                wave = 35.0 * np.sin(0.08 * r + 0.12 * c + 3.0 * t)
                g = int(np.clip(160.0 + wave, 90, 255))
            else:
                g = 200

            color = (0, g, 0)  # BGR：绿色
            cv2.putText(
                img,
                ch,
                (x, y),
                FONT,
                FONT_SCALE,
                color,
                FONT_THICKNESS,
                cv2.LINE_AA,
            )
    return img


def compute_rows_for_aspect(num_cols: int, frame_w: int, frame_h: int) -> int:
    """
    根据摄像头宽高比与字符单元格宽高比，计算行数，使画面比例尽量自然。
    """
    if frame_w <= 0 or frame_h <= 0:
        return max(1, num_cols // 2)
    # 字符格不是正方形：补偿纵向拉伸感
    aspect = (frame_h / frame_w) * (CELL_W / CELL_H)
    rows = int(round(num_cols * aspect))
    return max(1, rows)


def open_camera(index: int = 0) -> cv2.VideoCapture:
    """
    打开摄像头。在 macOS 上若失败，常见原因是未授予终端/IDE 摄像头权限。
    """
    cap = cv2.VideoCapture(index)
    # 部分设备需要稍等再判断 isOpened
    if not cap.isOpened():
        cap.release()
        cap = cv2.VideoCapture(index)
    return cap


def save_ascii_snapshot(img_bgr: np.ndarray) -> str:
    """将当前 ASCII 渲染图保存到 output/，返回保存路径。"""
    ensure_output_dir()
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = os.path.join(OUTPUT_DIR, f"ascii_frame_{ts}.png")
    ok = cv2.imwrite(path, img_bgr)
    if not ok:
        raise RuntimeError(f"无法写入文件: {path}")
    return path


def print_camera_permission_help() -> None:
    """在摄像头打不开时提示用户检查 macOS 权限。"""
    print()
    print("无法打开摄像头。请检查：")
    print("  1) 系统设置 → 隐私与安全性 → 相机：为「终端」或「Cursor」等运行环境开启权限。")
    print("  2) 没有其他应用独占摄像头。")
    print("  3) 外接显示器合上盖子时，部分机型会使用外置摄像头索引；可尝试改 main.py 中 VideoCapture(0) 为 1。")
    print()


def main() -> int:
    ensure_output_dir()

    cap = open_camera(0)
    if not cap.isOpened():
        print_camera_permission_help()
        print("错误：cv2.VideoCapture(0) 打开失败。", file=sys.stderr)
        return 1

    # 降低缓冲，减少延迟（若设备不支持会被忽略）
    try:
        cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
    except Exception:
        pass

    num_cols = DEFAULT_COLS
    use_matrix_charset = True
    charset = CHARSET_MATRIX

    print("控制说明：")
    print("  q  退出")
    print("  +  提高密度（更多列）")
    print("  -  降低密度")
    print("  m  在「矩阵字符集」与「经典 ASCII 渐变」之间切换")
    print("  s  将当前 ASCII 画面保存到 output/ 文件夹")
    print()
    print("提示：请用鼠标点击视频窗口以确保键盘事件发送到该窗口。")

    cv2.namedWindow(WINDOW_NAME, cv2.WINDOW_AUTOSIZE)

    while True:
        ok, frame = cap.read()
        if not ok or frame is None:
            print("警告：读取帧失败，尝试继续…", file=sys.stderr)
            continue

        frame_h, frame_w = frame.shape[:2]
        num_rows = compute_rows_for_aspect(num_cols, frame_w, frame_h)

        # BGR → 灰度
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        # 缩小到「字符网格」尺寸：每个像素对应一个字符
        small = cv2.resize(gray, (num_cols, num_rows), interpolation=cv2.INTER_AREA)

        char_indices = frame_to_ascii_indices(small, charset)
        ascii_img = render_ascii_image(char_indices, charset, CELL_W, CELL_H)

        cv2.imshow(WINDOW_NAME, ascii_img)

        # waitKey 的返回值在低 8 位是 ASCII；兼容不同平台
        key = cv2.waitKey(1) & 0xFF

        if key in (ord("q"), ord("Q")):
            break
        elif key in (ord("+"), ord("=")):  # = 键在部分键盘上无需按 Shift
            num_cols = min(MAX_COLS, num_cols + 4)
        elif key in (ord("-"), ord("_")):
            num_cols = max(MIN_COLS, num_cols - 4)
        elif key in (ord("m"), ord("M")):
            use_matrix_charset = not use_matrix_charset
            charset = CHARSET_MATRIX if use_matrix_charset else CHARSET_NORMAL
            mode = "矩阵字符集" if use_matrix_charset else "经典 ASCII"
            print(f"已切换为：{mode}")
        elif key in (ord("s"), ord("S")):
            try:
                path = save_ascii_snapshot(ascii_img)
                print(f"已保存：{path}")
            except Exception as e:
                print(f"保存失败：{e}", file=sys.stderr)

    cap.release()
    cv2.destroyAllWindows()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
