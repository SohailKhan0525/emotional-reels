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
    duration = int(quote.get("duration", 12))
    text_file = OUT / "reel_text.txt"
    text_file.write_text(quote["text"], encoding="utf-8")

    font = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
    video_filter = (
        f"drawtext=fontfile={font}:textfile={text_file}:fontcolor=0xf6f0f4:"
        "fontsize=62:line_spacing=28:fix_bounds=true:"
        "x=(w-text_w)/2:y=(h-text_h)/2:"
        "box=1:boxcolor=0x080910@0.28:boxborderw=48,"
        "vignette=PI/4,fade=t=in:st=0:d=1,"
        f"fade=t=out:st={max(duration - 1, 1)}:d=1,format=yuv420p"
    )
    output_video = OUT / "reel.mp4"
    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-f", "lavfi", "-i",
        f"color=c=0x171522:s=1080x1920:r=30:d={duration}",
    ]
    if MUSIC.exists():
        cmd += ["-stream_loop", "-1", "-i", str(MUSIC)]

    cmd += ["-vf", video_filter, "-t", str(duration),
            "-c:v", "libx264", "-preset", "medium", "-crf", "20",
            "-r", "30", "-pix_fmt", "yuv420p"]
    if MUSIC.exists():
        cmd += ["-map", "0:v:0", "-map", "1:a:0", "-af",
                f"afade=t=in:st=0:d=1,afade=t=out:st={max(duration - 2, 1)}:d=2,volume=0.22",
                "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-shortest"]
    else:
        cmd += ["-an"]
        print("No assets/music/background.mp3 found: generated a silent draft. Auto-publishing will be skipped.")

    cmd += ["-movflags", "+faststart", str(output_video)]
    subprocess.run(cmd, check=True)
    (OUT / "caption.txt").write_text(quote.get("caption", ""), encoding="utf-8")
    (OUT / "quote.json").write_text(
        json.dumps(quote, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"Rendered Reel draft: {output_video}; quote index={index}; embedded_audio={MUSIC.exists()}")


if __name__ == "__main__":
    main()
