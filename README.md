# Real-time Webcam ASCII (Matrix style)

Display **green-on-black** Matrix-style ASCII art in an OpenCV window from either your **MacBook camera** or a **local video file** (same look and controls).

The optional **launcher** (`ui.py` / `main.py --gui`) is an English **tkinter** window: **Use Camera (Real-time)** and **Select Video File…** use **black text** on light gray buttons; **Exit** stays on a dark red style row.

## Preview

![OpenCV window showing webcam feed as green Matrix-style ASCII on black background](docs/preview.png)

## Requirements

- macOS
- Python 3.9+ (3.10 or newer recommended)
- Camera permission (see below; only for webcam mode)
- The simple UI uses **tkinter** (included with Python on macOS—no extra package)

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

Activate the venv, then choose webcam (default) or a video file:

**Webcam (default)**

```bash
source .venv/bin/activate
python main.py
```

**Video file** (path can be absolute or relative; formats depend on your OpenCV build—commonly `.mp4`, `.mov`, `.avi`)

```bash
python main.py --video /path/to/your_clip.mp4
# short form
python main.py -v ~/Movies/sample.mov
```

**Simple UI (file picker + webcam)** — English launcher with two primary actions (black labels on light buttons) plus **Exit**. It opens the standard macOS **Open** dialog so you can browse **Desktop**, **Movies**, or any folder where you saved an exported clip. No extra `pip` packages (tkinter only).

```bash
python ui.py
# same thing:
python main.py --gui
```

**Photos (library) videos:** the Photos library (`.photoslibrary`) is not a normal folder of standalone video files. In the **Photos** app, select the video → **File → Export → Export Unmodified Original** (or **Export 1 Video…**) to **Desktop** or **Movies**, then pick that file in the UI.

**Click the video window** so it has keyboard focus, then use the keys below.

| Key | Action |
|-----|--------|
| `q` | Quit |
| `+` or `=` | Increase density (more columns, finer detail, slightly more CPU) |
| `-` | Decrease density |
| `m` | Toggle between Matrix-style glyphs (`0`, `1`, `M`, `@`, …) and a longer classic ASCII ramp |
| `s` | Save the current ASCII frame as a PNG under `output/` |
| `r` | **Video file only:** jump back to the start and play again |

## macOS camera permission

On first run, macOS may ask to allow camera access—choose **Allow**.

If nothing appears or the camera fails to open:

1. Open **System Settings → Privacy & Security → Camera**.
2. Enable the app that actually runs Python (e.g. **Terminal**, **iTerm**, or **Cursor**), depending on where you run `python main.py`.
3. Fully quit that app, reopen it, and run `python main.py` again.

If `VideoCapture(0)` fails, try changing `open_camera(0)` to `open_camera(1)` in `main.py` (some setups use index `1` for an external or virtual camera).

Video mode does **not** need camera permission. If a file fails to open, check the path and codec (try re-encoding to H.264 MP4 if needed).

## Project layout

```
.
├── main.py              # CLI entry (`--video`, `--gui`)
├── ui.py                # Tk launcher: Use Camera / Select Video File… / Exit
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
