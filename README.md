# Verse Films — reel scheduler

Posts 3D and miniature reels to Instagram (@ifversefilms) automatically, twice a day:
**8:00 AM and 7:30 PM IST** (GitHub Actions, free). YouTube comes later.

The old Zack-D Shorts pipeline and InsideYou Studio app are in `archive/`.

## Add a video
Upload into `queue/` (GitHub website: open `queue/` > Add file > Upload files):

```
queue/001-tiny-kitchen.mp4
queue/001-tiny-kitchen.txt     <- caption + hashtags (optional, same name)
```

Videos go out in filename order, so number them (`001-`, `002-`...). Each slot posts one video.
After posting, the files leave `queue/` and a line is added to `posted/log.csv`.
If a post fails, the video stays and is retried at the next slot (GitHub emails you about the failure).
Keep each MP4 under 100 MB (GitHub's file limit). Instagram wants 9:16, 3–90 s.

## One-time setup
1. **IG_TOKEN** — In the Meta developer app (Instagram product > API setup with Instagram login),
   generate an access token for @ifversefilms (professional account). Add it in this repo:
   Settings > Secrets and variables > Actions > New repository secret > `IG_TOKEN`.
2. **GH_PAT** (keeps the token alive) — github.com/settings/personal-access-tokens > fine-grained,
   only this repo, permission "Secrets: Read and write". Save it as secret `GH_PAT`.
   `refresh-ig-token` then renews IG_TOKEN every Monday.
3. Test: Actions > post-reels > Run workflow (tick "dry run" first, then run it for real).

## Note
This repo is public, so anything in `queue/` can be seen before it's posted.
