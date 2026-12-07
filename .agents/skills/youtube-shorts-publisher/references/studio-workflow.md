# YouTube Studio workflow

## Channel defaults

- Channel: `Your Channel`
- Channel ID: `UCxxxxxxxxxxxxxxxxxxxxxx`
- Content language: English
- Category: `Pets & Animals` / `Evcil ve Yabani Hayvanlar`
- Audience: general audience; not made for kids
- Initial upload visibility: private
- Comments: on, basic moderation

If the video content contradicts these defaults, do not apply them automatically; ask the user.

## Order

1. Verify the open YouTube Studio tab and the correct channel with visual/DOM evidence.
2. Before opening the file picker, read the upload instructions of the relevant browser skill.
3. Upload the MP4; fill in the title and description while the upload is running.
4. Set `not made for kids`, English, the animal category, limited tags and the correct AI/altered-content disclosure. Choose the AI disclosure only from file/production evidence; do not guess.
5. If there is no related video, leave it empty. Text burned into the video does not mean there is a separate caption track.
6. Wait for the copyright and eligibility checks. Make clear that the result is not final and does not prove rights ownership.
7. Prepare the visibility as public.
8. If the user instructed a public share, state the video and channel and ask for confirmation; complete the `Yayınla` (Publish) action only after a clear yes. For an upload-only request leave it private; for an audit/prepare-only request do not publish.
9. After publishing, verify the URL, title, channel and public visibility. Do not record an unverified result as successful.

## Stop conditions

- Wrong channel or account
- User sign-in required
- CAPTCHA, security warning or account verification
- Mismatch between the MP4 and the existing draft
- Duplicate video or missing/invalid publish history
- Copyright or policy issue in the YouTube check
- No upload/publish request from the user
