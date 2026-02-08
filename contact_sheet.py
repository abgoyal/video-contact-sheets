#!/usr/bin/env -S uv run
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""
Generate video contact sheets.

Creates a grid of thumbnails from video files with timestamps on each frame
and a header showing filename and total duration. Output is saved as JPG
in the current working directory.

Requirements:
    ffmpeg and ffprobe must be installed and available in PATH.

Usage:
    contact_sheet.py <video> [video ...]

Examples:
    contact_sheet.py movie.mp4
    contact_sheet.py *.mkv
    contact_sheet.py /path/to/videos/*.mp4
"""

import argparse
import subprocess
import sys
from pathlib import Path

# Configuration
COLS = 4            # thumbnails per row
ROWS = 20           # rows of thumbnails
THUMB_WIDTH = 300   # thumbnail width in pixels (height auto-scaled)
TITLE_SIZE = 22     # header text font size
TIMESTAMP_SIZE = 14 # timestamp font size
HEADER_HEIGHT = 80  # header height in pixels

TOTAL_FRAMES = COLS * ROWS


def get_duration(file: Path) -> float | None:
    """Get video duration in seconds using ffprobe."""
    result = subprocess.run(
        [
            "ffprobe", "-v", "error",
            "-select_streams", "v:0",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(file),
        ],
        capture_output=True,
        text=True,
    )
    try:
        return float(result.stdout.strip())
    except ValueError:
        return None


def format_duration(seconds: float) -> str:
    """Format seconds as HH:MM:SS."""
    s = int(seconds)
    return f"{s // 3600:02d}:{(s % 3600) // 60:02d}:{s % 60:02d}"


def generate_contact_sheet(file: Path) -> bool:
    """Generate contact sheet for a video file. Returns True on success."""
    duration = get_duration(file)
    if duration is None:
        print(f"Skip: {file} (couldn't read duration)", file=sys.stderr)
        return False

    output = Path.cwd() / f"{file.stem}.jpg"
    readable_duration = format_duration(duration)

    # Escape colons for ffmpeg drawtext filter
    safe_title = f"{file.name}  |  {readable_duration}".replace(":", r"\:")

    # Build timestamp using ffmpeg expression evaluation (HH:MM:SS from t in seconds)
    timestamp = (
        r"%{eif\:floor(t/3600)\:d\:2}\:"
        r"%{eif\:floor(mod(t\,3600)/60)\:d\:2}\:"
        r"%{eif\:floor(mod(t\,60))\:d\:2}"
    )

    vf = (
        f"fps={TOTAL_FRAMES}/{duration},"
        f"scale={THUMB_WIDTH}:-1,"
        f"drawtext=text='{timestamp}':"
        f"x=8:y=h-th-10:fontcolor=white:fontsize={TIMESTAMP_SIZE}:"
        f"box=1:boxcolor=black@0.6,"
        f"tile={COLS}x{ROWS},"
        f"pad=iw:ih+{HEADER_HEIGHT}:0:{HEADER_HEIGHT}:color=black,"
        f"drawtext=text='{safe_title}':"
        f"x=(w-text_w)/2:y=({HEADER_HEIGHT}-th)/2:"
        f"fontcolor=yellow:fontsize={TITLE_SIZE}"
    )

    print(f"Generating: {file}")

    result = subprocess.run(
        [
            "ffmpeg", "-i", str(file),
            "-vf", vf,
            "-frames:v", "1",
            "-y", "-hide_banner", "-loglevel", "error",
            str(output),
        ]
    )

    if result.returncode == 0:
        print(f"Created: {output}")
        return True
    else:
        print(f"Failed: {file}", file=sys.stderr)
        return False


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate contact sheets from video files.",
        epilog="Output JPGs are saved in the current working directory.",
    )
    parser.add_argument(
        "videos",
        nargs="+",
        type=Path,
        help="video files to process",
    )
    args = parser.parse_args()

    failed = 0
    for file in args.videos:
        if file.is_file():
            if not generate_contact_sheet(file):
                failed += 1
        else:
            print(f"Skip: {file} (not a file)", file=sys.stderr)
            failed += 1

    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
