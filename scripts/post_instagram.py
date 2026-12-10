"""Post the next Reel waiting in queue/ to Instagram (@ifversefilms).

Run by .github/workflows/post-reels.yml at 8:00 AM and 7:30 PM IST.

queue/ layout (posted in filename order):
    queue/001-tiny-kitchen.mp4
    queue/001-tiny-kitchen.txt      <- caption + hashtags (optional)

After a successful post the MP4 + caption are removed from queue/ and a line is added to posted/log.csv.
On failure nothing is removed, so the same video is retried at the next slot.

Env: IG_TOKEN (Instagram User access token, Instagram API with Instagram Login).
     DRY_RUN=1 to only show what would be posted.
"""
import csv
import datetime as dt
import os
import sys
import time
from pathlib import Path

import requests

GRAPH = "https://graph.instagram.com"
VER = "v26.0"
ROOT = Path(__file__).resolve().parent.parent
QUEUE = ROOT / "queue"
LOG = ROOT / "posted" / "log.csv"
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
VIDEO_EXT = {".mp4", ".mov"}


def err(r):
    try:
        e = r.json().get("error") or {}
        return f"{r.status_code}: {e.get('message') or r.text[:300]}"
    except Exception:
        return f"{r.status_code}: {r.text[:300]}"


def next_item():
    vids = sorted(p for p in QUEUE.iterdir() if p.suffix.lower() in VIDEO_EXT) if QUEUE.exists() else []
    if not vids:
        return None, ""
    v = vids[0]
    cap_file = v.with_suffix(".txt")
    caption = cap_file.read_text(encoding="utf-8").strip() if cap_file.exists() else ""
    return v, caption


def me(token):
    r = requests.get(f"{GRAPH}/{VER}/me", params={"fields": "user_id,username", "access_token": token}, timeout=30)
    if not r.ok:
        sys.exit("Instagram rejected IG_TOKEN - " + err(r))
    j = r.json()
    return str(j.get("user_id") or j.get("id")), j.get("username", "")


def create_container(token, uid, video, caption):
    """Resumable upload: send the file bytes straight to Instagram (no public URL needed)."""
    h = {"Authorization": f"Bearer {token}"}
    r = requests.post(f"{GRAPH}/{VER}/{uid}/media", headers=h, timeout=60,
                      data={"media_type": "REELS", "upload_type": "resumable",
                            "caption": caption[:2200], "share_to_feed": "true"})
    if not r.ok:
        raise RuntimeError("Instagram didn't create the Reel - " + err(r))
    cid, uri = r.json()["id"], r.json().get("uri")
    if not uri:
        uri = f"https://rupload.facebook.com/ig-api-upload/{VER}/{cid}"
    size = video.stat().st_size
    with open(video, "rb") as f:
        u = requests.post(uri, data=f, timeout=600,
                          headers={"Authorization": f"OAuth {token}", "offset": "0", "file_size": str(size)})
    if not u.ok:
        raise RuntimeError("Video upload failed - " + err(u))
    return cid


def wait_ready(token, cid):
    h = {"Authorization": f"Bearer {token}"}
    t0 = time.time()
    while time.time() - t0 < 900:
        time.sleep(15)
        s = requests.get(f"{GRAPH}/{VER}/{cid}", headers=h, params={"fields": "status_code,status"}, timeout=30)
        if not s.ok:
            continue
        code = s.json().get("status_code", "")
        print("  processing:", code, flush=True)
        if code == "FINISHED":
            return
        if code in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Instagram couldn't process the video ({s.json().get('status', code)})")
    raise RuntimeError("Instagram took more than 15 minutes to process the video")


def publish(token, uid, cid):
    h = {"Authorization": f"Bearer {token}"}
    p = None
    for attempt in range(4):
        p = requests.post(f"{GRAPH}/{VER}/{uid}/media_publish", headers=h, data={"creation_id": cid}, timeout=60)
        if p.ok:
            break
        time.sleep(10 * (attempt + 1))
    if not p.ok:
        raise RuntimeError("Publish failed - " + err(p))
    mid = p.json()["id"]
    q = requests.get(f"{GRAPH}/{VER}/{mid}", headers=h, params={"fields": "permalink"}, timeout=30)
    return mid, (q.json().get("permalink", "") if q.ok else "")


def main():
    video, caption = next_item()
    if not video:
        print("Queue is empty - nothing to post. Add an MP4 to queue/.")
        return
    print(f"Next up: {video.name} ({video.stat().st_size / 1e6:.1f} MB)")
    print("Caption:", (caption[:120] + "...") if len(caption) > 120 else caption or "(none)")
    if os.environ.get("DRY_RUN") == "1":
        print("DRY_RUN - not posting.")
        return
    token = os.environ.get("IG_TOKEN", "").strip()
    if not token:
        sys.exit("IG_TOKEN secret is missing (repo Settings > Secrets and variables > Actions)")
    uid, username = me(token)
    print(f"Posting to @{username}")
    cid = create_container(token, uid, video, caption)
    wait_ready(token, cid)
    mid, link = publish(token, uid, cid)
    print("Posted:", link or mid)

    LOG.parent.mkdir(exist_ok=True)
    new = not LOG.exists()
    with open(LOG, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["posted_at_ist", "file", "instagram_url", "media_id"])
        w.writerow([dt.datetime.now(IST).isoformat(timespec="minutes"), video.name, link, mid])
    video.unlink()
    video.with_suffix(".txt").unlink(missing_ok=True)


if __name__ == "__main__":
    main()
