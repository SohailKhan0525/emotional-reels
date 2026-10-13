from __future__ import annotations

import hashlib
import json
import os
import subprocess
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
QUOTES = ROOT / "content" / "quotes.json"
MUSIC = ROOT / "assets" / "music" / "background.mp3"
OUT = ROOT / "output"

# Five fixed 2-second beats: black, purple, blue, burgundy, black.
DURATION_SECONDS = 10
BACKGROUND_BEATS = [
    "drawbox=x=0:y=0:w=iw:h=ih:color=0x000000:t=fill:enable='between(t\\,2\\,4)'",
    "drawbox=x=0:y=0:w=iw:h=ih:color=0x182448:t=fill:enable='between(t\\,4\\,6)'",
    "drawbox=x=0:y=0:w=iw:h=ih:color=0x51243A:t=fill:enable='between(t\\,6\\,8)'",
]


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
    text_file = OUT / "reel_text.txt"
    text_file.write_text(quote["text"], encoding="utf-8")

    font = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
    # Keep the quote text larger, centered, and legible on a vertical phone screen.
    video_filters = [
        *BACKGROUND_BEATS,
        f"drawtext=fontfile={font}:textfile={text_file}:fontcolor=0xfaf7ff:"
        "fontsize=82:line_spacing=32:fix_bounds=true:"
        "x=(w-text_w)/2:y=(h-text_h)/2:"
        "box=1:boxcolor=0x080910@0.30:boxborderw=54",
        "fade=t=in:st=0:d=0.25",
        f"fade=t=out:st={DURATION_SECONDS - 0.35}:d=0.35",
        "format=yuv420p",
    ]
    video_filter = ",".join(video_filters)
    output_video = OUT / "reel.mp4"
    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-f", "lavfi", "-i",
        f"color=c=black:s=1080x1920:r=30:d={DURATION_SECONDS}",
    ]
    if MUSIC.exists():
        cmd += ["-stream_loop", "-1", "-i", str(MUSIC)]

    cmd += [
        "-vf", video_filter, "-t", str(DURATION_SECONDS),
        "-c:v", "libx264", "-preset", "medium", "-crf", "20",
        "-r", "30", "-pix_fmt", "yuv420p",
    ]
    if MUSIC.exists():
        cmd += [
            "-map", "0:v:0", "-map", "1:a:0", "-af",
            f"afade=t=in:st=0:d=0.25,afade=t=out:st={DURATION_SECONDS - 1}:d=1,volume=0.22",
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
    (OUT / "quote.json").write_text(
        json.dumps(output_quote, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(
        f"Rendered {DURATION_SECONDS}s Reel draft: {output_video}; "
        f"quote index={index}; embedded_audio={MUSIC.exists()}"
    )


if __name__ == "__main__":
    main()
