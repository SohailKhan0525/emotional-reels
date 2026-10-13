# Emotional Reels Automator

Python + FFmpeg creates emotional text-based Instagram Reels and GitHub Actions can publish them through Meta's official Instagram Graph API.

## Safe defaults
- Scheduled runs: 12:00 and 15:00 UTC (17:30 and 20:30 India Standard Time).
- Publishing remains disabled until the Actions variable `ENABLE_PUBLISH` is set to `true`.
- Publishing is skipped unless `assets/music/background.mp3` exists.
- Use only audio/media you own or are licensed to publish. Never commit API tokens.

## Preview
Python 3.11+ and FFmpeg are required locally:
```bash
pip install -r requirements.txt
python src/generate_reel.py
```
Preview output is written to `output/`. Without the music file, generation creates a silent preview only; publishing is blocked.

## Add the same music to every Reel
Upload your licensed track as `assets/music/background.mp3`. The renderer loops this same track for each video. Add the file through GitHub (or another private asset workflow) only if you have rights to store it there.

## Configure GitHub Actions
In **Settings → Secrets and variables → Actions**, add these repository secrets:
- `IG_USER_ID`
- `IG_ACCESS_TOKEN`
- `CLOUDINARY_CLOUD_NAME`
- `CLOUDINARY_API_KEY`
- `CLOUDINARY_API_SECRET`

Add these repository variables:
- `ENABLE_PUBLISH` = `false` initially
- `META_GRAPH_API_VERSION` = a currently supported version from Meta's official documentation
- Optional `META_GRAPH_BASE_URL` = `https://graph.facebook.com` for the Facebook Login API flow

Run the workflow manually with publishing unchecked and inspect the uploaded preview artifact. Only enable publishing after audio, credentials, and an actual test are verified.

## Instagram / Meta requirements
This starter targets the Facebook Login Graph API flow: an Instagram professional account connected to a Facebook Page, with an access token and the required Instagram publishing permissions. Setup differs for Instagram Login. Check Meta's current documentation for supported API version, permissions, account eligibility, and limits.

## Public video hosting
The publishing script uploads each MP4 to Cloudinary so Meta can fetch a public HTTPS video URL. Check Cloudinary's current plan limits and terms.

Scheduled Actions can start late; this is not exact-time delivery. GitHub-hosted runners are ephemeral, so generated content is selected from the quote list based on date and run slot.
