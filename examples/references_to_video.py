"""Muse Video 2 from reference images. Needs LOOPLING_API_KEY and the requests package.

Up to 20 images, each a public http(s) URL. Name them in the prompt by their place in the list:
@Image1 is the first, @Image2 the second. Reference images cost nothing extra.
Muse Video 2 takes reference images or a first frame, not both, and no reference video or audio.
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
        "prompt": "The man from @Image1 walks into the café from @Image2 and orders at the counter",
        "reference_image_urls": ["https://example.com/man.png", "https://example.com/cafe.png"],
        "aspect_ratio": "16:9",
        "resolution": "720p",
        "duration": 10,
    },
)
res.raise_for_status()
generation_id = res.json()["id"]

while True:
    poll = requests.get(f"{API}/{generation_id}", headers=HEADERS)
    poll.raise_for_status()
    gen = poll.json()
    if gen["status"] == "succeeded":
        break
    if gen["status"] in ("failed", "cancelled"):
        raise RuntimeError((gen.get("error") or {}).get("message", gen["status"]))
    time.sleep(5)

with open("cafe.mp4", "wb") as f:
    f.write(requests.get(gen["video"]["url"]).content)
