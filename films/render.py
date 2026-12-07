"""Render a code film: films/<name>/film.js exports setup(THREE, ctx) -> {duration, render(t)}.

  python3 render.py <name> --preview 0,3.5,9 [--w 540]     -> out/<name>/preview.jpg (contact sheet)
  python3 render.py <name> [--fps 30] [--w 1080] [--from 0 --to 36]  -> out/<name>/picture.mp4
The page renders each frame at an exact time t, so the picture is deterministic and lines up with sound.
"""
import argparse
import base64
import functools
import http.server
import io
import os
import subprocess
import sys
import threading
import time

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.abspath(__file__))
CHROME = "/opt/pw-browsers/chromium-1243/chrome-linux64/chrome"

ap = argparse.ArgumentParser()
ap.add_argument("name")
ap.add_argument("--preview")
ap.add_argument("--w", type=int, default=1080)
ap.add_argument("--fps", type=int, default=30)
ap.add_argument("--from", dest="t0", type=float, default=0)
ap.add_argument("--to", dest="t1", type=float, default=None)
ap.add_argument("--out")
a = ap.parse_args()
W, H = a.w, a.w * 16 // 9
OUT = os.path.join(ROOT, "out", a.name)
os.makedirs(OUT, exist_ok=True)

handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
http.server.SimpleHTTPRequestHandler.log_message = lambda *x: None
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
threading.Thread(target=srv.serve_forever, daemon=True).start()
url = f"http://127.0.0.1:{srv.server_port}/player.html?film={a.name}&w={W}&h={H}"

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
    pg = b.new_page(viewport={"width": W, "height": H})
    logs = []
    pg.on("console", lambda m: logs.append(m.text) if m.type in ("error", "warning") else None)
    pg.on("pageerror", lambda e: logs.append("PAGEERROR " + str(e)))
    pg.goto(url)
    try:
        pg.wait_for_function("window.FILM_READY === true", timeout=120000)
    except Exception:
        print("\n".join(logs[-20:])); raise
    dur = pg.evaluate("window.FILM_DURATION")
    grab = lambda t: Image.open(io.BytesIO(base64.b64decode(pg.evaluate(f"window.frameAt({t})").split(",", 1)[1]))).convert("RGB")
    if a.preview:
        ts = [float(x) for x in a.preview.split(",")]
        ims = []
        for t in ts:
            s = time.time(); im = grab(t); ims.append(im); print(f"t={t} {time.time()-s:.2f}s", flush=True)
        tw, th = 270, 480
        cols = min(len(ims), 6); rows = (len(ims) + 5) // 6
        sheet = Image.new("RGB", (tw * cols, th * rows))
        for i, im in enumerate(ims):
            sheet.paste(im.resize((tw, th)), ((i % 6) * tw, (i // 6) * th))
        path = a.out or os.path.join(OUT, "preview.jpg")
        sheet.save(path, quality=88)
        if len(ims) <= 2:
            for i, im in enumerate(ims): im.save(os.path.join(OUT, f"still_{ts[i]}.jpg"), quality=92)
        print(path)
    else:
        t1 = a.t1 if a.t1 is not None else dur
        n = int(round((t1 - a.t0) * a.fps))
        path = a.out or os.path.join(OUT, "picture.mp4")
        ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(a.fps), "-i", "-",
                               "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
                               "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-movflags", "+faststart", path],
                              stdin=subprocess.PIPE)
        s = time.time()
        for i in range(n):
            ff.stdin.write(grab(a.t0 + i / a.fps).tobytes())
            if i % 60 == 0:
                el = time.time() - s
                print(f"frame {i}/{n}  {el:.0f}s  eta {el / (i + 1) * (n - i - 1):.0f}s", flush=True)
        ff.stdin.close(); ff.wait()
        print(path)
    errs = [l for l in logs if "GPU stall" not in l and "WebGL" not in l]
    if errs: print("console:", "\n".join(errs[-10:]))
    b.close()
