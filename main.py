#!/usr/bin/env python3
"""
摄像头或视频文件 → 绿色字符矩阵风格 ASCII 艺术（OpenCV 窗口显示）。

默认：实时摄像头。
可选：python main.py --video path/to/file.mp4

依赖：OpenCV、NumPy（见 requirements.txt）。
"""

from __future__ import annotations

import argparse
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

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(SCRIPT_DIR, "output")

WINDOW_WEBCAM = "ASCII Webcam (Matrix Style)"
WINDOW_VIDEO = "ASCII Video (Matrix Style)"


def ensure_output_dir() -> None:
    """若不存在则创建 output 目录。"""
    os.makedirs(OUTPUT_DIR, exist_ok=True)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Matrix-style green ASCII art from webcam or a video file.",
    )
    parser.add_argument(
        "--video",
        "-v",
        metavar="PATH",
        default=None,
        help="Path to a video file (e.g. .mp4, .mov). If omitted, uses the default camera.",
    )
    parser.add_argument(
        "--gui",
        action="store_true",
        help="Open the simple tkinter launcher (pick a file or use webcam).",
    )
    return parser.parse_args()


def brightness_to_char_index(gray_value: np.ndarray, num_levels: int) -> np.ndarray:
    """
    将 0~255 的灰度值映射到 [0, num_levels-1] 的字符索引。
    gray_value: 任意形状的 uint8 数组。
    """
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
    img = np.zeros((h, w, 3), dtype=np.uint8)

    t = time.time()
    for r in range(rows):
        for c in range(cols):
            idx = int(char_indices[r, c])
            ch = charset[idx]
            x = c * cell_w + 1
            y = (r + 1) * cell_h - 4

            if matrix_shimmer:
                wave = 35.0 * np.sin(0.08 * r + 0.12 * c + 3.0 * t)
                g = int(np.clip(160.0 + wave, 90, 255))
            else:
                g = 200

            color = (0, g, 0)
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
    """根据画面宽高比与字符单元格宽高比，计算行数。"""
    if frame_w <= 0 or frame_h <= 0:
        return max(1, num_cols // 2)
    aspect = (frame_h / frame_w) * (CELL_W / CELL_H)
    rows = int(round(num_cols * aspect))
    return max(1, rows)


def build_ascii_frame(frame: np.ndarray, num_cols: int, charset: str) -> np.ndarray:
    """单帧 BGR → 缩小灰度 → 字符索引 → ASCII 渲染图（与摄像头/视频共用）。"""
    frame_h, frame_w = frame.shape[:2]
    num_rows = compute_rows_for_aspect(num_cols, frame_w, frame_h)
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    small = cv2.resize(gray, (num_cols, num_rows), interpolation=cv2.INTER_AREA)
    char_indices = frame_to_ascii_indices(small, charset)
    return render_ascii_image(char_indices, charset, CELL_W, CELL_H)


def open_camera(index: int = 0) -> cv2.VideoCapture:
    """打开摄像头。"""
    cap = cv2.VideoCapture(index)
    if not cap.isOpened():
        cap.release()
        cap = cv2.VideoCapture(index)
    return cap


def open_video_file(path: str) -> cv2.VideoCapture | None:
    """打开本地视频文件；失败返回 None。"""
    expanded = os.path.abspath(os.path.expanduser(path))
    if not os.path.isfile(expanded):
        print(f"错误：找不到文件：{expanded}", file=sys.stderr)
        return None
    cap = cv2.VideoCapture(expanded)
    if not cap.isOpened():
        print(f"错误：无法用 OpenCV 打开视频：{expanded}", file=sys.stderr)
        return None
    return cap


def video_playback_delay_ms(cap: cv2.VideoCapture) -> int:
    """
    根据视频 FPS 计算 waitKey 延迟（毫秒），使播放节奏接近原片。
    部分文件的 FPS 元数据不可靠，此时回退到 30fps。
    """
    fps = float(cap.get(cv2.CAP_PROP_FPS) or 0.0)
    if fps <= 1.0 or fps > 120.0:
        fps = 30.0
    return max(1, int(round(1000.0 / fps)))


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
    print("  3) 外接显示器合上盖子时，部分机型会使用外置摄像头索引；可尝试改代码中 VideoCapture(0) 为 1。")
    print()


def print_controls(*, video_mode: bool) -> None:
    print("控制说明：")
    print("  q  退出")
    print("  +  提高密度（更多列）")
    print("  -  降低密度")
    print("  m  在「矩阵字符集」与「经典 ASCII 渐变」之间切换")
    print("  s  将当前 ASCII 画面保存到 output/ 文件夹")
    if video_mode:
        print("  r  从头重新播放（仅视频文件模式）")
    print()
    print("提示：请用鼠标点击视频窗口以确保键盘事件发送到该窗口。")


def run_ascii_session(video_path: str | None) -> int:
    """
    运行主循环：video_path 为 None 时使用摄像头，否则为视频文件路径。
    供 main.py 命令行与 ui.py 图形界面共用。
    """
    ensure_output_dir()

    if video_path:
        cap = open_video_file(video_path)
        if cap is None:
            return 1
        window_name = WINDOW_VIDEO
        is_file = True
        frame_delay_ms = video_playback_delay_ms(cap)
    else:
        cap = open_camera(0)
        if not cap.isOpened():
            print_camera_permission_help()
            print("错误：cv2.VideoCapture(0) 打开失败。", file=sys.stderr)
            return 1
        try:
            cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        except Exception:
            pass
        window_name = WINDOW_WEBCAM
        is_file = False
        frame_delay_ms = 1

    num_cols = DEFAULT_COLS
    use_matrix_charset = True
    charset = CHARSET_MATRIX

    print_controls(video_mode=is_file)
    if is_file and video_path:
        print(f"视频模式：{os.path.abspath(os.path.expanduser(video_path))}")
        print(f"播放节奏：约每帧等待 {frame_delay_ms} ms（按视频 FPS 估算）。")
    print()

    cv2.namedWindow(window_name, cv2.WINDOW_AUTOSIZE)

    while True:
        ok, frame = cap.read()
        if not ok or frame is None:
            if is_file:
                print("视频已播放完毕（或无法继续读取）。")
                break
            print("警告：读取帧失败，尝试继续…", file=sys.stderr)
            continue

        ascii_img = build_ascii_frame(frame, num_cols, charset)
        cv2.imshow(window_name, ascii_img)

        key = cv2.waitKey(frame_delay_ms) & 0xFF

        if key in (ord("q"), ord("Q")):
            break
        elif key in (ord("+"), ord("=")):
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
        elif is_file and key in (ord("r"), ord("R")):
            cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            print("已从头重新播放。")

    cap.release()
    cv2.destroyAllWindows()
    return 0


def main() -> int:
    args = parse_args()
    if args.gui:
        from ui import run_launcher

        run_launcher()
        return 0
    return run_ascii_session(args.video)


if __name__ == "__main__":
    raise SystemExit(main())
