from __future__ import annotations

import hashlib
import json
import os
import subprocess
import textwrap
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
QUOTES = ROOT / "content" / "quotes.json"
MUSIC = ROOT / "assets" / "music" / "background.mp3"
OUT = ROOT / "output"

# Clean minimalist style: pure black background, white centered text, 9:16 vertical.
DURATION_SECONDS = 10
FRAME_WIDTH = 1080
FRAME_HEIGHT = 1920
WRAP_WIDTH = 20


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    quotes = json.loads(QUOTES.read_text(encoding="utf-8"))
    if not quotes:
        raise SystemExit("content/quotes.json is empty")

    now = datetime.now(timezone.utc)
    slot = os.getenv("REEL_SLOT", "auto")
    key = f"{now:%Y-%m-%d}-{slot if slot != 'auto' else now.hour // 3}"
    index = int(hashlib.sha256(key.encode()).hexdigest(), 16) % len(quotes)
    quote = quotes[index]

    # Wrap each supplied line so long lines cannot run off the vertical frame.
    source_lines = str(quote["text"]).splitlines()
    wrapped_lines = []
    for line in source_lines:
        if not line.strip():
            wrapped_lines.append("")
        else:
            wrapped_lines.extend(textwrap.wrap(
                line, width=WRAP_WIDTH, break_long_words=True, break_on_hyphens=False
            ))
    wrapped_text = "\n".join(wrapped_lines).strip()
    text_file = OUT / "reel_text.txt"
    text_file.write_text(wrapped_text, encoding="utf-8")

    font = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
    # Larger, high-contrast type with a subtle shadow; no color panels or background changes.
    video_filter = (
        f"drawtext=fontfile={font}:textfile={text_file}:fontcolor=white:"
        "fontsize=76:line_spacing=24:fix_bounds=true:"
        "x=(w-text_w)/2:y=(h-text_h)/2:"
        "shadowcolor=black@0.85:shadowx=2:shadowy=3,"
        "fade=t=in:st=0:d=0.2,"
        f"fade=t=out:st={DURATION_SECONDS - 0.3}:d=0.3,"
        "setsar=1,format=yuv420p"
    )
    output_video = OUT / "reel.mp4"
    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-f", "lavfi", "-i",
        f"color=c=black:s={FRAME_WIDTH}x{FRAME_HEIGHT}:r=30:d={DURATION_SECONDS}",
    ]
    if MUSIC.exists():
        cmd += ["-stream_loop", "-1", "-i", str(MUSIC)]

    cmd += [
        "-vf", video_filter, "-t", str(DURATION_SECONDS),
        "-c:v", "libx264", "-preset", "medium", "-crf", "20",
        "-r", "30", "-s", f"{FRAME_WIDTH}x{FRAME_HEIGHT}",
        "-pix_fmt", "yuv420p",
    ]
    if MUSIC.exists():
        cmd += [
            "-map", "0:v:0", "-map", "1:a:0", "-af",
            f"afade=t=in:st=0:d=0.2,afade=t=out:st={DURATION_SECONDS - 1}:d=1,volume=0.22",
            "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-shortest",
        ]
    else:
        cmd += ["-an"]
        print("No assets/music/background.mp3 found: generated a silent draft. Auto-publishing will be skipped.")

    cmd += ["-movflags", "+faststart", str(output_video)]
    subprocess.run(cmd, check=True)
    (OUT / "caption.txt").write_text(quote.get("caption", ""), encoding="utf-8")
    output_quote = dict(quote)
    output_quote["duration"] = DURATION_SECONDS
    output_quote["text"] = wrapped_text
    (OUT / "quote.json").write_text(
        json.dumps(output_quote, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(
        f"Rendered {DURATION_SECONDS}s 9:16 black-background Reel: {output_video}; "
        f"quote index={index}; embedded_audio={MUSIC.exists()}"
    )


if __name__ == "__main__":
    main()
