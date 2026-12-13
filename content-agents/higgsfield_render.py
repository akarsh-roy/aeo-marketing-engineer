#!/usr/bin/env python3
"""Render approved ad concepts with the Higgsfield API: an image, then a short video from it.

Reads concepts.json (from make_content.py). For each concept whose status is
"approved", it submits the image prompt to a Higgsfield text-to-image model,
waits for the result, then sends that image to an image-to-video model. Files
are downloaded straight away, because Higgsfield's output URLs expire.

Dry run by default: prints what it would send and how many paid jobs that is.
Nothing is sent, and nothing is spent, without --render.

  python3 higgsfield_render.py --concepts concepts.json --out renders/            # dry run
  HF_API_KEY_ID=... HF_API_KEY_SECRET=... \
  python3 higgsfield_render.py --concepts concepts.json --out renders/ --render --max-jobs 4

API as documented at docs.higgsfield.ai (Dec 2026):
  POST https://api.higgsfield.ai/{model_id}         Authorization: Key {id}:{secret}
  -> {"status": "queued", "request_id", "status_url", "cancel_url"}
  GET  status_url -> queued | in_progress | completed | failed | nsfw | canceled
  completed image: images[0].url · completed video: video.url
Failed and moderated (nsfw) requests aren't charged.

Python 3.9+, standard library only. Keys stay on the server: never in a browser or a repo.
"""
import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request
import uuid

BASE = os.environ.get("HF_BASE_URL", "https://api.higgsfield.ai")  # override only for testing
TERMINAL = {"completed", "failed", "nsfw", "canceled"}


def auth_header():
    kid, secret = os.environ.get("HF_API_KEY_ID"), os.environ.get("HF_API_KEY_SECRET")
    if not kid or not secret:
        sys.exit("set HF_API_KEY_ID and HF_API_KEY_SECRET (Higgsfield Console > API keys)")
    return f"Key {kid}:{secret}"


def call(method, url, auth, body=None, idem=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method,
                                 headers={"Authorization": auth, "Content-Type": "application/json",
                                          "User-Agent": "higgsfield-render/1.0"})
    if idem:
        req.add_header("Idempotency-Key", idem)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            raw = r.read()
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"{method} {url} -> HTTP {e.code}: {e.read()[:300]!r}") from None


def run_job(model, args, auth, timeout_s=900, every_s=5):
    """Submit one generation and poll until it ends. Returns the final status JSON."""
    sub = call("POST", f"{BASE}/{model}", auth, args, idem=str(uuid.uuid4()))
    status_url = sub.get("status_url") or f"{BASE}/requests/{sub['request_id']}/status"
    waited = 0
    res = sub
    while res.get("status") not in TERMINAL:
        if waited > timeout_s:
            raise RuntimeError(f"timed out after {timeout_s}s: {sub.get('request_id')}")
        time.sleep(every_s)
        waited += every_s
        every_s = min(every_s * 1.5, 30)
        res = call("GET", status_url, auth)
    res["request_id"] = sub.get("request_id")
    return res


def download(url, path):
    req = urllib.request.Request(url, headers={"User-Agent": "higgsfield-render/1.0"})
    with urllib.request.urlopen(req, timeout=120) as r, open(path, "wb") as f:
        f.write(r.read())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--concepts", required=True)
    ap.add_argument("--out", required=True, help="folder for images, videos and manifest.json")
    ap.add_argument("--render", action="store_true", help="actually call Higgsfield (costs money)")
    ap.add_argument("--max-jobs", type=int, default=2, help="cap on paid jobs this run (image + video = 2)")
    ap.add_argument("--no-video", action="store_true", help="images only")
    ap.add_argument("--include-drafts", action="store_true", help="also render concepts not yet approved")
    args = ap.parse_args()

    data = json.load(open(args.concepts, encoding="utf-8"))
    if data.get("problems"):
        sys.exit("concepts.json lists problems to fix first (see the 'problems' field)")
    todo = [c for c in data["concepts"] if args.include_drafts or c.get("status") == "approved"]
    if not todo:
        sys.exit("no concepts with status 'approved'. Approve some in concepts.json, or pass --include-drafts for a test.")

    plan = []
    for c in todo:
        plan.append((c, "image", c["image"]["model"], {"prompt": c["image"]["prompt"]}))
        if not args.no_video:
            plan.append((c, "video", c["video"]["model"],
                         {"prompt": c["video"]["prompt"], "image_url": "<from the image job>",
                          "duration": c["video"].get("duration", 6)}))

    print(f"{len(plan)} paid jobs planned for {len(todo)} concepts (cap this run: {args.max_jobs}).")
    for c, kind, model, body in plan:
        print(f"  {c['id']} {kind:5} POST {BASE}/{model}  {json.dumps(body)[:110]}...")
    if not args.render:
        print("Dry run: nothing sent. Add --render to generate.")
        return
    if len(plan) > args.max_jobs:
        sys.exit(f"{len(plan)} jobs exceeds --max-jobs {args.max_jobs}; raise it on purpose or approve fewer concepts")

    auth = auth_header()
    os.makedirs(args.out, exist_ok=True)
    manifest = []
    for c in todo:
        entry = {"id": c["id"], "angle": c["angle"], "hook": c["hook"]}
        img = run_job(c["image"]["model"], {"prompt": c["image"]["prompt"]}, auth)
        entry["image_status"] = img["status"]
        if img["status"] != "completed":
            entry["error"] = img.get("error")
            manifest.append(entry)
            print(f"{c['id']}: image {img['status']}")
            continue
        img_url = img["images"][0]["url"]
        img_path = os.path.join(args.out, f"{c['id']}-image.png")
        download(img_url, img_path)
        entry["image"] = img_path
        if not args.no_video:
            vid = run_job(c["video"]["model"], {"prompt": c["video"]["prompt"], "image_url": img_url,
                                                "duration": c["video"].get("duration", 6)}, auth)
            entry["video_status"] = vid["status"]
            if vid["status"] == "completed":
                vid_path = os.path.join(args.out, f"{c['id']}-video.mp4")
                download(vid["video"]["url"], vid_path)
                entry["video"] = vid_path
            else:
                entry["error"] = vid.get("error")
        manifest.append(entry)
        print(f"{c['id']}: {entry.get('image')} {entry.get('video', '')}")
    json.dump(manifest, open(os.path.join(args.out, "manifest.json"), "w"), indent=2)
    print(f"wrote {os.path.join(args.out, 'manifest.json')}")


if __name__ == "__main__":
    main()
