#!/usr/bin/env python3
"""
Simple launcher: webcam or pick a local video via the system file dialog.
Uses the standard-library tkinter (no extra pip dependency).
"""

from __future__ import annotations

import tkinter as tk
from tkinter import filedialog, messagebox, font as tkfont


# Common exports from Photos / macOS: .mov, .m4v, .mp4
VIDEO_FILETYPES = [
    ("Video files (MOV / MP4 / M4V …)", "*.mov *.mp4 *.m4v *.MOV *.MP4 *.M4V *.avi *.AVI *.mkv *.MKV *.webm *.WEBM"),
    ("All files", "*.*"),
]


def _matrix_style(root: tk.Tk) -> None:
    root.configure(bg="#050805")
    root.option_add("*Font", "Helvetica 13")


def _run_session_then_restore(root: tk.Tk, video_path: str | None) -> None:
    """Hide Tk while OpenCV runs, then restore the window (better focus on macOS)."""
    root.withdraw()
    root.update_idletasks()
    try:
        # Import after Tk init (slightly more reliable on some setups)
        from main import run_ascii_session

        code = run_ascii_session(video_path)
        if code != 0 and video_path is not None:
            messagebox.showerror(
                "Could not open video",
                "OpenCV could not open this file, or the path is invalid.\n\n"
                "Tip: In the Photos app, export the video to Desktop or Movies, then pick that file here.\n"
                "(Do not open raw files inside the .photoslibrary package.)",
                parent=root,
            )
    except Exception as e:
        messagebox.showerror("Error", str(e), parent=root)
    finally:
        root.deiconify()
        root.lift()
        root.attributes("-topmost", True)
        root.after(300, lambda: root.attributes("-topmost", False))
        root.focus_force()


def run_launcher() -> None:
    root = tk.Tk()
    root.title("Matrix ASCII — Launcher")
    root.minsize(420, 320)
    root.geometry("480x360")
    _matrix_style(root)

    bg = "#050805"
    accent = "#33ff66"
    dim = "#88aa88"

    title_font = tkfont.Font(family="Helvetica", size=17, weight="bold")
    body_font = tkfont.Font(family="Helvetica", size=12)

    tk.Label(
        root,
        text="Webcam or video file → Matrix-style ASCII",
        font=title_font,
        bg=bg,
        fg=accent,
        wraplength=440,
        justify=tk.CENTER,
    ).pack(pady=(24, 8))

    tk.Label(
        root,
        text="Photos library: select a video in Photos → File → Export → save to Desktop or Movies, then use “Select Video File…” below.",
        font=body_font,
        bg=bg,
        fg=dim,
        wraplength=420,
        justify=tk.LEFT,
    ).pack(pady=(0, 20), padx=28)

    # Primary actions: black text on light button (readable + matches request)
    btn_primary = dict(
        font=body_font,
        bg="#d8dcd8",
        fg="#000000",
        activebackground="#c4c8c4",
        activeforeground="#000000",
        relief=tk.FLAT,
        padx=16,
        pady=12,
        cursor="hand2",
        width=30,
    )

    tk.Button(
        root,
        text="Use Camera (Real-time)",
        command=lambda: _run_session_then_restore(root, None),
        **btn_primary,
    ).pack(pady=6)

    def pick_video() -> None:
        path = filedialog.askopenfilename(
            parent=root,
            title="Choose a video file",
            filetypes=VIDEO_FILETYPES,
        )
        if path:
            _run_session_then_restore(root, path)

    tk.Button(
        root,
        text="Select Video File…",
        command=pick_video,
        **btn_primary,
    ).pack(pady=6)

    tk.Button(
        root,
        text="Exit",
        command=root.destroy,
        font=body_font,
        bg="#220808",
        fg="#ff6666",
        activebackground="#441010",
        activeforeground="#ffaaaa",
        relief=tk.FLAT,
        padx=16,
        pady=8,
        cursor="hand2",
        width=30,
    ).pack(pady=(18, 8))

    tk.Label(
        root,
        text="In the preview window: q quit  |  +/- density  |  m charset  |  s snapshot  |  r restart (video only)",
        font=("Helvetica", 10),
        bg=bg,
        fg="#446644",
    ).pack(side=tk.BOTTOM, pady=12)

    root.mainloop()


if __name__ == "__main__":
    run_launcher()
