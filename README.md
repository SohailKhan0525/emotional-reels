# Emotional Reels — generate, then add music in Instagram

This project generates original emotional text-based vertical videos. For **Route B**, it does not embed Hans Zimmer's “S.T.A.Y.” audio and does not automatically publish to Instagram. You add the track using Instagram's music picker, then publish manually.

## Daily plan
GitHub Actions generates two different Reel drafts per day at approximately 17:30 and 20:30 India Standard Time (12:00 and 15:00 UTC). Scheduled workflow runs can be delayed by GitHub. Each run saves a preview MP4 and caption as a downloadable workflow artifact.

## How to use each Reel
1. Open the repository's **Actions** tab.
2. Open the latest successful **Generate emotional Reel drafts** run.
3. Download its artifact and extract the ZIP.
4. Open Instagram, create a Reel, and upload `reel.mp4`.
5. Use Instagram's music picker to search for **S.T.A.Y. — Hans Zimmer** and add it if available for your account/region.
6. Adjust the music volume, preview the result, paste `caption.txt`, and publish manually.

Availability and permitted use of music depend on Instagram's licensing, account type, region, and the track's current availability. Use music only through options Instagram makes available to your account.

## Preview locally
Python 3.11+ and FFmpeg are required:
```bash
pip install -r requirements.txt
python src/generate_reel.py
```
The video is written to `output/reel.mp4` and the caption to `output/caption.txt`. The video intentionally contains no music.

## Make it emotional
There are 100 original cinematic, stoic, cosmic, grief-and-resilience scripts in `content/quotes.json`, inspired by the emotional scale and moral weight of superhero sci-fi stories without copying film dialogue. Edit this file to add or revise original text and captions. The generator chooses a quote based on the date and run slot so the two daily drafts can differ. Review every draft before posting.

## Important
- This workflow only generates drafts. It does not post to Instagram and does not need Instagram API credentials.
- Do not commit copyrighted music or credentials.
- The project is a starter; inspect the preview and adjust styling/content before relying on it daily.
