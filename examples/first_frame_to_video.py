"""Muse Video 2 from a first frame. Needs LOOPLING_API_KEY and the requests package.

The frame is a public http(s) image: the clip opens on it. With no aspect_ratio, the clip takes the
supported ratio closest to the frame. Muse Video 2 takes no last frame, and a prompt is always required.
"""
import os
import time

import requests

API = "https://loopling.ai/v1/video/generations"
HEADERS = {"Authorization": f"Bearer {os.environ['LOOPLING_API_KEY']}"}

res = requests.post(
    API,
    headers=HEADERS,
    json={
        "model": "muse-video-2",
        "prompt": "The balloon's burner flares and it climbs as the mist drifts through the valley below",
        "first_frame_url": "https://raw.githubusercontent.com/loopling-ai/comfyui-loopling-video/main/docs/references/balloon.webp",
        "resolution": "720p",
        "duration": 4,
    },
)
res.raise_for_status()
generation_id = res.json()["id"]
print("Submitted", generation_id)

while True:
    poll = requests.get(f"{API}/{generation_id}", headers=HEADERS)
    if poll.status_code >= 429:  # on a 429 or a 5xx, read again
        time.sleep(5)
        continue
    poll.raise_for_status()
    gen = poll.json()
    if gen["status"] == "succeeded":
        break
    if gen["status"] in ("failed", "cancelled"):
        raise RuntimeError((gen.get("error") or {}).get("message", gen["status"]))
    time.sleep(5)

with open("climb.mp4", "wb") as f:
    f.write(requests.get(gen["video"]["url"]).content)
