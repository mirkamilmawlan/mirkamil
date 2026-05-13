# Real-time Webcam ASCII (Matrix style)

Capture video from your MacBook camera and display it live in an OpenCV window as **green-on-black** ASCII art—a readable, terminal-style take on the *Matrix* “digital rain” look.

## Preview

![OpenCV window showing webcam feed as green Matrix-style ASCII on black background](docs/preview.png)

## Requirements

- macOS
- Python 3.9+ (3.10 or newer recommended)
- Camera permission (see below)

## Installation

From the project directory:

```bash
cd /path/to/this/project
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Use **`opencv-python`** so `cv2.imshow` can open a window. If you only install `opencv-python-headless`, GUI windows are not available—this app needs the regular `opencv-python` package.

## Run

```bash
source .venv/bin/activate
python main.py
```

**Click the video window** so it has keyboard focus, then use the keys below.

| Key | Action |
|-----|--------|
| `q` | Quit |
| `+` or `=` | Increase density (more columns, finer detail, slightly more CPU) |
| `-` | Decrease density |
| `m` | Toggle between Matrix-style glyphs (`0`, `1`, `M`, `@`, …) and a longer classic ASCII ramp |
| `s` | Save the current ASCII frame as a PNG under `output/` |

## macOS camera permission

On first run, macOS may ask to allow camera access—choose **Allow**.

If nothing appears or the camera fails to open:

1. Open **System Settings → Privacy & Security → Camera**.
2. Enable the app that actually runs Python (e.g. **Terminal**, **iTerm**, or **Cursor**), depending on where you run `python main.py`.
3. Fully quit that app, reopen it, and run `python main.py` again.

If `VideoCapture(0)` fails, try changing `open_camera(0)` to `open_camera(1)` in `main.py` (some setups use index `1` for an external or virtual camera).

## Project layout

```
.
├── main.py              # Entry point
├── requirements.txt     # Dependencies
├── README.md
├── docs/
│   └── preview.png      # README screenshot
└── output/              # PNGs saved with the `s` key
```

## Performance

Higher density means more characters per frame. If an older MacBook stutters, press `-` to lower density. You can also change the default in `main.py` (`DEFAULT_COLS`).

## License

Educational use—modify as you like.
