# contact_sheet

Generate video contact sheets - a grid of thumbnails with timestamps.

## Features

- Extracts evenly-spaced frames from video files
- Timestamps on each thumbnail (HH:MM:SS)
- Header with filename and total duration
- Outputs JPG to current directory
- Supports any format ffmpeg can read

## Requirements

- Python 3.10+
- [uv](https://github.com/astral-sh/uv) (recommended) or just Python
- ffmpeg and ffprobe in PATH

## Installation

```bash
# Clone and make executable
git clone https://github.com/YOUR_USERNAME/contact_sheet.git
cd contact_sheet
chmod +x contact_sheet.py

```

## Usage

```bash
# With uv (auto-handles Python environment)
./contact_sheet.py video.mp4

# Multiple files
./contact_sheet.py *.mkv

# Or run directly with uv
uv run contact_sheet.py video.mp4
```

Output files are saved in the current working directory as `<video_name>.jpg`.

## Configuration

Edit the constants at the top of `contact_sheet.py`:

| Option | Default | Description |
|--------|---------|-------------|
| `COLS` | 4 | Thumbnails per row |
| `ROWS` | 20 | Number of rows |
| `THUMB_WIDTH` | 300 | Thumbnail width in pixels |
| `TITLE_SIZE` | 22 | Header font size |
| `TIMESTAMP_SIZE` | 14 | Timestamp font size |
| `HEADER_HEIGHT` | 80 | Header height in pixels |

## License

MIT
