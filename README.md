# Emotional Reels — automatic generation and gated publishing

This project generates original emotional vertical Reels from 102 scripts and can publish through Meta's official Instagram Graph API **only after all safety gates are deliberately enabled**.

## Important: publishing starts disabled
No Reel will be published unless all of these repository Actions variables are explicitly set to the string `true`:
- `ENABLE_PUBLISH`
- `LICENSED_AUDIO_CONFIRMED` — you have obtained the rights needed to embed the exact audio recording in the generated videos and publish it this way
- `LIVE_POSTING_APPROVED` — set this only after you have reviewed a test Reel and explicitly decided to enable live posting

These variables are not set by the workflow. Leave them unset or false until you have permission for the audio and have approved the test. The manual workflow's publish checkbox is an additional gate.

## Audio requirement
Upload the authorized audio recording you are permitted to embed as `assets/music/background.mp3`. The renderer embeds this same track in every generated video. If the file is absent, it creates a silent preview and skips publishing. A song's presence in Instagram's music picker does not by itself grant permission to extract it, embed it into a separate file, or use it with the API. If you cannot obtain embedding rights for Hans Zimmer's “S.T.A.Y.”, do not set `LICENSED_AUDIO_CONFIRMED=true`; use Instagram's music picker and publish manually instead.

## Configure secrets
In **Settings → Secrets and variables → Actions → Secrets**, add:
- `IG_USER_ID`
- `IG_ACCESS_TOKEN`
- `CLOUDINARY_CLOUD_NAME`
- `CLOUDINARY_API_KEY`
- `CLOUDINARY_API_SECRET`

Never paste these secrets into chat or commit them to the repository.

## Configure variables
Under **Settings → Secrets and variables → Actions → Variables**, add `META_GRAPH_API_VERSION` with a currently supported Meta Graph API version. Optionally set `META_GRAPH_BASE_URL` to `https://graph.facebook.com` for the Facebook Login API flow.

For the Instagram publishing flow in this starter, your Instagram account must meet Meta's current professional-account, Page connection, permission, token, and publishing requirements. Verify the current official Meta documentation for the API flow and permissions applicable to your account.

## Schedule
Scheduled runs are configured for 12:00 and 15:00 UTC (17:30 and 20:30 India Standard Time). GitHub scheduled runs can be delayed. Each run creates a preview artifact. To test, use **Actions → Generate and publish emotional Reels → Run workflow** with `request_publish` unchecked.

## Test before enabling
1. Add an audio file only after confirming the appropriate rights.
2. Configure secrets and the Meta API version.
3. Run with publishing unchecked and inspect the artifact/video/audio/caption.
4. Test API access and publishing with a controlled test only when ready.
5. After reviewing the test and explicitly approving live posting, set the three safety variables to `true`. This activates scheduled publishing.

If you cannot obtain embedding rights for the exact recording, keep the safety gates off and add the song through Instagram's own music picker for manual publishing.
