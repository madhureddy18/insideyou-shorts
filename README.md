# Verse Films Studio

Your free website for posting 3D and miniature Reels to **@ifversefilms**:
**https://madhureddy18.github.io/insideyou-shorts/**

- Add a video on the site (or Claude drops one in `queue/`), set caption + up to 5 hashtags, then **Post now** or **Schedule**.
- **Next free slot** fills the next open 8:00 AM / 7:30 PM (IST) time, so two a day go out without clashes.
- Nothing posts unless you schedule it or press Post now. Scheduled Reels go out within ~1–2 minutes of their time.
- ✂️ **Cut video** trims a queued video (runs on GitHub Actions, ~1–2 min). **Undo cut** brings back the original.
- Posted Reels show under "Posted" with an Instagram link (`posted.json`).

How it works: the site saves videos into `queue/` in this repo; GitHub Actions posts them with the official
Instagram API (`post.yml` → `post.py`). `wait.yml` holds the schedule so posts go out on time. Free, no servers.

## Secrets (Settings → Secrets and variables → Actions)
- `IG_TOKEN` – the @ifversefilms Instagram token.
- `GH_PAT` – fine-grained GitHub token for this repo with *Secrets: Read and write*; `refresh-ig-token.yml` uses it
  every Monday to keep IG_TOKEN alive.

The website asks for a fine-grained GitHub token for this repo with **Contents** and **Actions** = *Read and write*
(saved only in your browser).

The repo is public because Instagram downloads videos from a public link. Old Zack-D pipeline: `archive/`.
