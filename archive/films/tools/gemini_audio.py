"""Gemini audio for films: narration (TTS) and, when the key has access, music (Lyria).

    GEMINI_API_KEY=... python films/tools/gemini_audio.py films/<name>/audio.json films/<name>/audio

audio.json:
  {"tts_model": "auto" | "<model id>",
   "jobs": [{"file": "n01.wav", "voice": "Charon", "text": "...", "style": "Read like a warm nature documentary narrator"}],
   "music": [{"file": "score.wav", "prompt": "...", "seconds": 40}]}   # optional

Writes 24 kHz mono WAVs for TTS, plus models.txt (what this key can use) and report.json.
"""
import base64
import json
import os
import struct
import sys
import time
import urllib.error
import urllib.request

KEY = os.environ["GEMINI_API_KEY"]
API = "https://generativelanguage.googleapis.com/v1beta"


def call(method, path, body=None):
    url = f"{API}/{path}{'&' if '?' in path else '?'}key={KEY}"
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method, headers={"Content-Type": "application/json"})
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            msg = e.read().decode()[:600]
            if e.code in (429, 500, 503) and attempt < 4:
                time.sleep(8 * (attempt + 1))
                continue
            raise RuntimeError(f"{e.code} {msg}")


def wav(path, pcm, rate=24000, ch=1):
    with open(path, "wb") as f:
        f.write(b"RIFF" + struct.pack("<I", 36 + len(pcm)) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, ch, rate, rate * ch * 2, ch * 2, 16))
        f.write(b"data" + struct.pack("<I", len(pcm)) + pcm)


def main():
    cfg = json.load(open(sys.argv[1]))
    out = sys.argv[2]
    os.makedirs(out, exist_ok=True)
    models, tok = [], ""
    while True:
        r = call("GET", "models?pageSize=200" + (f"&pageToken={tok}" if tok else ""))
        models += [m["name"].split("/", 1)[1] for m in r.get("models", [])]
        tok = r.get("nextPageToken")
        if not tok:
            break
    open(os.path.join(out, "models.txt"), "w").write("\n".join(models) + "\n")
    tts = [m for m in models if "tts" in m]
    pref = cfg.get("tts_model", "auto")
    best = ["gemini-3.8-flash-tts", "gemini-2.5-pro-preview-tts", "gemini-3.1-flash-tts-preview", "gemini-2.5-flash-preview-tts"]
    order = ([pref] if pref != "auto" else []) + [m for m in best if m in tts] + [m for m in tts if m not in best]
    report = {"tts_candidates": tts, "jobs": []}
    for job in cfg.get("jobs", []):
        text = (job.get("style", "").strip() + ": " if job.get("style") else "") + job["text"]
        body = {"contents": [{"parts": [{"text": text}]}],
                "generationConfig": {"responseModalities": ["AUDIO"],
                                     "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": job.get("voice", "Charon")}}}}}
        err = None
        for m in order:
            try:
                r = call("POST", f"models/{m}:generateContent", body)
                part = next(p for p in r["candidates"][0]["content"]["parts"] if "inlineData" in p)
                mime = part["inlineData"].get("mimeType", "")
                rate = int(mime.split("rate=")[1].split(";")[0]) if "rate=" in mime else 24000
                raw = base64.b64decode(part["inlineData"]["data"])
                if raw[:4] == b"RIFF":
                    open(os.path.join(out, job["file"]), "wb").write(raw)
                else:
                    wav(os.path.join(out, job["file"]), raw, rate)
                report["jobs"].append({"file": job["file"], "model": m, "mime": mime})
                order = [m] + [x for x in order if x != m]
                err = None
                break
            except Exception as e:
                err = f"{m}: {e}"
        if err:
            report["jobs"].append({"file": job["file"], "error": err})
        print(report["jobs"][-1], flush=True)
    # music with Lyria (optional; failures are reported, they don't fail the run)
    lyria = [m for m in ["lyria-3.5", "lyria-3-pro-preview", "lyria-3-clip-preview"] if m in models]
    report["music"] = []
    for job in cfg.get("music", []):
        done = None
        for m in lyria:
            for gen in ({"responseModalities": ["AUDIO"]}, {}):
                try:
                    r = call("POST", f"models/{m}:generateContent", {"contents": [{"parts": [{"text": job["prompt"]}]}], "generationConfig": gen})
                    parts = r["candidates"][0]["content"]["parts"]
                    part = next(p for p in parts if "inlineData" in p)
                    mime = part["inlineData"].get("mimeType", "")
                    ext = "mp3" if "mpeg" in mime or "mp3" in mime else "wav"
                    raw = base64.b64decode(part["inlineData"]["data"])
                    name = job["file"].rsplit(".", 1)[0] + "." + ext
                    if ext == "wav" and raw[:4] != b"RIFF":
                        rate = int(mime.split("rate=")[1].split(";")[0]) if "rate=" in mime else 48000
                        wav(os.path.join(out, name), raw, rate, 2 if "channels=2" in mime else 1)
                    else:
                        open(os.path.join(out, name), "wb").write(raw)
                    done = {"file": name, "model": m, "mime": mime, "text": " ".join(p.get("text", "") for p in parts)[:300]}
                    break
                except Exception as e:
                    done = {"file": job["file"], "error": f"{m}: {str(e)[:300]}"}
            if done and "error" not in done:
                break
        report["music"].append(done or {"file": job["file"], "error": "no lyria model"})
        print(report["music"][-1], flush=True)
    json.dump(report, open(os.path.join(out, "report.json"), "w"), indent=1)
    if any("error" in j for j in report["jobs"]):
        sys.exit(1)


if __name__ == "__main__":
    main()
