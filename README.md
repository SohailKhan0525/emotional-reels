# Emotional Reels — automatic generation and gated publishing

This project generates vertical Reels from its scripts using GitHub Actions. It can publish through Meta's official Instagram API only after all safety gates are deliberately enabled.

## Important: publishing starts disabled

No Reel will be published unless all of these repository Actions variables are explicitly set to the string `true`:
- `ENABLE_PUBLISH`
- `LICENSED_AUDIO_CONFIRMED` — you have the rights needed to embed the exact audio recording in generated videos and publish it this way
- `LIVE_POSTING_APPROVED` — set this only after reviewing a test Reel and explicitly deciding to enable live posting

Leave these unset or false until audio rights are confirmed and you approve a test. The manual workflow's publish checkbox is an additional gate.

## Audio requirement

The renderer uses `assets/music/background.mp3`. If the file is absent, the workflow can generate a silent preview but will skip publishing. A song being available in Instagram's music picker does not automatically grant permission to extract it, embed it in a separate video, or publish it through the API. Do not set `LICENSED_AUDIO_CONFIRMED=true` until you have confirmed rights for the exact recording.

## Configure repository secrets

In **Settings → Secrets and variables → Actions → Secrets**, add:
- `IG_USER_ID` — the Instagram professional account ID shown in Meta's Instagram Login setup
- `IG_ACCESS_TOKEN` — the Instagram Login token with `instagram_business_basic` and `instagram_business_content_publish`
- `CLOUDINARY_CLOUD_NAME`
- `CLOUDINARY_API_KEY`
- `CLOUDINARY_API_SECRET`

Never paste secrets into chat or commit them to the repository. Cloudinary is currently used to provide the public HTTPS video URL Instagram needs to fetch. Check its free-plan usage limits; don't upgrade or enter payment details just for this project.

## API configuration

The publisher now defaults to the Instagram Login host `https://graph.instagram.com` and API version `v26.0`. The workflow passes those defaults automatically, so `META_GRAPH_API_VERSION` and `META_GRAPH_BASE_URL` Actions variables are optional overrides.

This repository is set up for **Instagram Login**, which uses `instagram_business_basic` and `instagram_business_content_publish`; this flow does not require linking a Facebook Page. The Instagram account must be a professional Business or Creator account, and the token must have the required permission. A development-mode app may be limited to accounts/roles added to the app, and broader use may require App Review.

## Schedule and preview

Scheduled runs are configured for 12:00 and 15:00 UTC (17:30 and 20:30 India Standard Time). GitHub may delay scheduled runs. Each run creates a preview artifact with a 7-day retention period to help keep artifact storage within the private-repository plan allowance.

To test generation without publishing:
1. Open **Actions → Generate and publish emotional Reels**.
2. Choose **Run workflow**.
3. Leave `request_publish` unchecked.
4. Open the completed run and inspect its artifact.

## Before enabling live publishing

1. Confirm the music rights for `assets/music/background.mp3`.
2. Add the five repository secrets above.
3. Run a preview workflow and inspect the video, audio, and caption.
4. Confirm the token has the required Instagram Login publishing permission.
5. Only after reviewing and approving a real test post, set all three safety variables to `true`.

If you cannot confirm embedding rights for the exact recording, leave the safety gates off and add music through Instagram's music picker for manual publishing.
