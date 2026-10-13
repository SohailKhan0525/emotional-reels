from __future__ import annotations

import os
import time
from pathlib import Path

import cloudinary
import cloudinary.uploader
import requests

ROOT = Path(__file__).resolve().parents[1]
VIDEO = ROOT / "output" / "reel.mp4"
CAPTION = ROOT / "output" / "caption.txt"
MUSIC = ROOT / "assets" / "music" / "background.mp3"


def required(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise RuntimeError(f"Missing required secret/variable: {name}")
    return value


def main() -> None:
    if not VIDEO.exists():
        raise RuntimeError("output/reel.mp4 is missing; generate the Reel first.")
    if not MUSIC.exists():
        raise RuntimeError(
            "Refusing to publish: add your licensed track at assets/music/background.mp3 first."
        )

    cloud_name = required("CLOUDINARY_CLOUD_NAME")
    api_key = required("CLOUDINARY_API_KEY")
    api_secret = required("CLOUDINARY_API_SECRET")
    ig_id = required("IG_USER_ID")
    token = required("IG_ACCESS_TOKEN")
    version = os.getenv("META_GRAPH_API_VERSION", "v26.0").strip() or "v26.0"
    base_url = os.getenv("META_GRAPH_BASE_URL", "https://graph.instagram.com").rstrip("/")
    caption = CAPTION.read_text(encoding="utf-8").strip() if CAPTION.exists() else ""

    cloudinary.config(
        cloud_name=cloud_name, api_key=api_key, api_secret=api_secret, secure=True
    )
    uploaded = cloudinary.uploader.upload_large(
        str(VIDEO), resource_type="video", folder="emotional-reels",
        public_id=f"reel-{int(time.time())}", overwrite=False
    )
    video_url = uploaded.get("secure_url")
    if not video_url:
        raise RuntimeError("Cloudinary upload did not return a public HTTPS URL.")

    base = f"{base_url}/{version}"
    response = requests.post(
        f"{base}/{ig_id}/media",
        data={
            "media_type": "REELS",
            "video_url": video_url,
            "caption": caption,
            "share_to_feed": "true",
            "access_token": token,
        },
        timeout=60,
    )
    response.raise_for_status()
    container = response.json().get("id")
    if not container:
        raise RuntimeError(f"No Instagram container ID returned: {response.text}")

    deadline = time.time() + 900
    while time.time() < deadline:
        status_response = requests.get(
            f"{base}/{container}",
            params={"fields": "status_code,status", "access_token": token},
            timeout=30,
        )
        status_response.raise_for_status()
        payload = status_response.json()
        status = payload.get("status_code")
        print(f"Instagram processing status: {status}")
        if status == "FINISHED":
            break
        if status in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Instagram processing failed: {payload}")
        time.sleep(10)
    else:
        raise TimeoutError("Instagram did not finish processing within 15 minutes.")

    published = requests.post(
        f"{base}/{ig_id}/media_publish",
        data={"creation_id": container, "access_token": token},
        timeout=60,
    )
    published.raise_for_status()
    media_id = published.json().get("id")
    if not media_id:
        raise RuntimeError(f"Instagram publish returned no media ID: {published.text}")
    print(f"Published Instagram Reel. Media ID: {media_id}")


if __name__ == "__main__":
    main()
