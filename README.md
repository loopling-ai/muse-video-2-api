# Muse Video 2 API

loopling sells the Muse Video 2 API pay as you go, with no subscription: <!-- prices:start line model=muse-video-2 -->$0.0616 a second at 720p<!-- prices:end -->, sound included.<!-- prices:start next model=muse-video-2 --><!-- prices:end -->

**Meta's model. Up to 20 images it follows, sound in every clip.**
Muse Video 2 by REST API: a prompt, a first frame, or up to 20 reference images in; a 720p MP4 with sound out. One key, three calls.

[Get a key](https://loopling.ai/developers/keys) · [Model page](https://loopling.ai/developers/models/muse-video-2) · [Every price](https://loopling.ai/developers/pricing) · [API docs](https://loopling.ai/developers/docs/create-video-generation)

## Made on loopling

<a href="https://loopling.ai/developers/models/muse-video-2"><img src="assets/muse-video-2-hot-air-balloon.webp" width="640" alt="A hot-air balloon rising over misty green hills at sunrise, made with Muse Video 2"></a>

**A hot-air balloon rises over misty hills at sunrise.** The clip in the Playground on the [Muse Video 2 page](https://loopling.ai/developers/models/muse-video-2), rendered by loopling at `720p`, `16:9`, 8 seconds, with its own sound. Its prompt:

> A hot-air balloon drifts over misty green hills at sunrise; the burner flares and the basket rises toward the camera.

## Muse Video 2 API price per second

<!-- prices:start table models=muse-video-2 -->
| Model | `model` | 720p | Length |
| --- | --- | ---: | --- |
| Muse Video 2 | `muse-video-2` | $0.0616 | 4–30 s |

US dollars per second of video, audio included. From [`/v1/models`](https://loopling.ai/v1/models), read on January 1, 2027.
<!-- prices:end -->

A 5-second clip: <!-- prices:start clip5 model=muse-video-2 -->$0.31 at 720p<!-- prices:end -->. A first frame or reference images cost nothing extra.

What a video costs at each length, beside the official price: [Muse Video 2 API pricing](https://loopling.ai/developers/guides/muse-video-2-api-pricing).

The live list, no key needed:

```bash
curl https://loopling.ai/v1/models
```

## At a glance

| | Muse Video 2 |
| --- | --- |
| `model` | `muse-video-2` |
| Length | 4–30 s, whole seconds (5 when you leave it out) |
| Resolution | `720p` only |
| Aspect ratio | `21:9`, `16:9`, `4:3`, `1:1`, `3:4`, `9:16` |
| Starts from | Text, a first frame, or reference images |
| References | Up to 20 images, named `@Image1`, `@Image2`, … in the prompt |
| Prompt | Always required, up to <!-- prices:start chars model=muse-video-2 -->10,000<!-- prices:end --> characters |
| Sound | In every clip |

## What it does not take

Each of these answers `400` before anything is charged, with a sentence that says what to send instead.

- **No reference video or audio.** `reference_video_urls` and `reference_audio_urls` are refused: images only. For those, use PixVerse V7 ([pixverse-v7-api](https://github.com/loopling-ai/pixverse-v7-api)), Wan 3.0 ([wan-3.0-api](https://github.com/loopling-ai/wan-3.0-api)), Seedance 2.5, HappyWan or MAGI-2.
- **No last frame.** `last_frame_url` is refused: a first frame alone.
- **No first frame beside reference images.** One or the other (`conflicting_references`). To keep both, send the frame as one of `reference_image_urls`.
- **No silent clips.** Leave `generate_audio` out: `false` is refused.
- **No `adaptive` ratio.** Send one of the six fixed ratios, or leave `aspect_ratio` out with a first frame and the clip takes the ratio closest to it.
- **No 480p, 1080p or 4K.** `720p` only.
- **No `draft`, no `task`.** Muse Video 2 neither edits nor extends a clip.
- **No prompt-free clip.** An image alone is not enough: send a prompt with it.

## Quickstart

### Muse Video 2 in Claude Code, Codex and Cursor

Add our MCP server, sign in with your browser, and ask for a clip in the chat, from words or from your own picture. You need no API key, only one top-up, from $10.

Claude Code: run this in a terminal, then type `/mcp` in Claude Code, pick loopling and sign in.

```bash
claude mcp add --transport http --scope user loopling https://loopling.ai/mcp
```

Codex: run this in a terminal, then sign in on the page it opens.

```bash
codex mcp add loopling --url https://loopling.ai/mcp
```

Cursor, Gemini CLI, Claude's chat, and how to set what each may spend: [video generation MCP server](https://github.com/loopling-ai/video-generation-mcp).

### Muse Video 2 from your own code

You need a loopling account with one completed top-up, then a key from [API keys](https://loopling.ai/developers/keys). Set it as `LOOPLING_API_KEY`. Step by step: [Muse Video 2 API access](https://loopling.ai/developers/guides/muse-video-2-api-access).

### curl

It submits, prints the id, reads the status every 5 seconds, then saves the MP4. After a 429, a 5xx or a lost connection it reads again. It needs `curl` and `jq`. Stopped it early? The clip is still made: [read it by its id](https://loopling.ai/developers/docs/get-video-generation).

```bash
R=$(curl -sS https://loopling.ai/v1/video/generations \
  -H "Authorization: Bearer $LOOPLING_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "muse-video-2",
    "prompt": "A ferry crosses a grey harbour at first light; gulls lift off the rail as its horn sounds",
    "aspect_ratio": "16:9",
    "resolution": "720p",
    "duration": 5
  }')
ID=$(printf '%s' "$R" | jq -r '.id // empty')
echo "${ID:-$R}"

s=${ID:+queued}
while [ "$s" = queued ] || [ "$s" = running ]; do
  sleep 5
  R=$(curl -sS -w '%{http_code}' https://loopling.ai/v1/video/generations/$ID \
    -H "Authorization: Bearer $LOOPLING_API_KEY")
  case "$R" in *429|*5??) continue ;; esac
  s=$(printf '%s' "${R%???}" | jq -r '.error.message // .status')
  s=${s:-running}
done

[ "$s" = succeeded ] && curl -fL https://loopling.ai/v1/video/generations/$ID/content \
  -H "Authorization: Bearer $LOOPLING_API_KEY" \
  -o ferry.mp4
[ -z "$ID" ] || [ "$s" = succeeded ] || echo "Generation $ID ended: $s"
```

### Python

```python
import os
import time

import requests

API = "https://loopling.ai/v1/video/generations"
HEADERS = {"Authorization": f"Bearer {os.environ['LOOPLING_API_KEY']}"}

# 1. Submit
res = requests.post(
    API,
    headers=HEADERS,
    json={
        "model": "muse-video-2",
        "prompt": "A ferry crosses a grey harbour at first light; gulls lift off the rail as its horn sounds",
        "aspect_ratio": "16:9",
        "resolution": "720p",
        "duration": 5,
    },
)
res.raise_for_status()
generation_id = res.json()["id"]
print("Submitted", generation_id)

# 2. Poll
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

# 3. Download. The link is valid for 7 days.
with open("ferry.mp4", "wb") as f:
    f.write(requests.get(gen["video"]["url"]).content)
```

### Node

Node 18 or later. No package to install.

```javascript
import fs from 'node:fs'

const API = 'https://loopling.ai/v1/video/generations'
const key = process.env.LOOPLING_API_KEY
if (!key) throw new Error('Set LOOPLING_API_KEY first.')
const headers = { Authorization: `Bearer ${key}` }

// 1. Submit
const res = await fetch(API, {
  method: 'POST',
  headers: { ...headers, 'Content-Type': 'application/json' },
  body: JSON.stringify({
    model: 'muse-video-2',
    prompt: 'A ferry crosses a grey harbour at first light; gulls lift off the rail as its horn sounds',
    aspect_ratio: '16:9',
    resolution: '720p',
    duration: 5,
  }),
})
const generation = await res.json()
if (!res.ok) throw new Error(generation.error?.message ?? `HTTP ${res.status}`)
console.log('Submitted', generation.id)

// 2. Poll
let gen
for (;;) {
  const poll = await fetch(`${API}/${generation.id}`, { headers })
  if (poll.status >= 429) { // on a 429 or a 5xx, read again
    await new Promise((r) => setTimeout(r, 5000))
    continue
  }
  gen = await poll.json()
  if (!poll.ok) throw new Error(gen.error?.message ?? `HTTP ${poll.status}`)
  if (gen.status === 'succeeded') break
  if (gen.status === 'failed' || gen.status === 'cancelled') throw new Error(gen.error?.message ?? gen.status)
  await new Promise((r) => setTimeout(r, 5000))
}

// 3. Download. The link is valid for 7 days.
const file = await fetch(gen.video.url)
await fs.promises.writeFile('ferry.mp4', Buffer.from(await file.arrayBuffer()))
```

### From reference images, in Python

Send up to 20 public image URLs in `reference_image_urls` and name them in the prompt by their place in the list: `@Image1` is the first, `@Image2` the second.

```python
import os

import requests

res = requests.post(
    "https://loopling.ai/v1/video/generations",
    headers={"Authorization": f"Bearer {os.environ['LOOPLING_API_KEY']}"},
    json={
        "model": "muse-video-2",
        "prompt": "The hot-air balloon from @Image1 drifts along the sea cliff from @Image2 at golden hour; its burner flares and gulls call below",
        "reference_image_urls": [
            "https://raw.githubusercontent.com/loopling-ai/comfyui-loopling-video/main/docs/references/balloon.webp",
            "https://raw.githubusercontent.com/loopling-ai/comfyui-loopling-video/main/docs/references/sea-cliff.webp",
        ],
        "aspect_ratio": "16:9",
        "resolution": "720p",
        "duration": 4,
    },
)
res.raise_for_status()
print(res.json()["id"])  # poll it as in the quickstart
```

Made with this example, as pasted: two images in, one 4-second clip with sound out. A clip this long costs <!-- prices:start cost model=muse-video-2 resolution=720p seconds=4 -->$0.25<!-- prices:end -->.

| `@Image1` | `@Image2` | The clip (click to play) |
| --- | --- | --- |
| <img src="https://raw.githubusercontent.com/loopling-ai/comfyui-loopling-video/main/docs/references/balloon.webp" width="270" alt="Reference image 1: a hot-air balloon over green hills"> | <img src="https://raw.githubusercontent.com/loopling-ai/comfyui-loopling-video/main/docs/references/sea-cliff.webp" width="270" alt="Reference image 2: a grassy sea cliff at golden hour"> | <a href="assets/muse-video-2-balloon-sea-cliff.mp4"><img src="assets/muse-video-2-balloon-sea-cliff.webp" width="270" alt="The same balloon drifting along the same sea cliff, its burner lit and gulls below, made with Muse Video 2"></a> |

### From a first frame, in Python

Send a public image URL as `first_frame_url`. The clip opens on it.

```python
import os

import requests

res = requests.post(
    "https://loopling.ai/v1/video/generations",
    headers={"Authorization": f"Bearer {os.environ['LOOPLING_API_KEY']}"},
    json={
        "model": "muse-video-2",
        "prompt": "The balloon's burner flares and it climbs as the mist drifts through the valley below",
        "first_frame_url": "https://raw.githubusercontent.com/loopling-ai/comfyui-loopling-video/main/docs/references/balloon.webp",
        "resolution": "720p",
        "duration": 4,
    },
)
res.raise_for_status()
print(res.json()["id"])  # poll it as in the quickstart
```

Leave `aspect_ratio` out and the clip takes the supported ratio closest to the frame.

## Examples

The same code as files: [`quickstart.sh`](examples/quickstart.sh), [`quickstart.py`](examples/quickstart.py), [`quickstart.mjs`](examples/quickstart.mjs), [`references_to_video.py`](examples/references_to_video.py) and [`first_frame_to_video.py`](examples/first_frame_to_video.py).

## Questions

### What is Muse Video 2?

Muse Video 2 is Meta's video model. It turns text, a first frame, or up to 20 reference images into a clip of 4–30 seconds at 720p, always with sound. On the loopling API, its model id is `muse-video-2`.

### What does the Muse Video 2 API cost per second?

Muse Video 2 costs <!-- prices:start line model=muse-video-2 -->$0.0616 a second at 720p<!-- prices:end -->, sound included. Each clip is billed per delivered second, rounded up to the cent once.<!-- prices:start next model=muse-video-2 --><!-- prices:end -->

### What does a 5-second, 10-second or 30-second Muse Video 2 video cost?

A 5-second clip costs <!-- prices:start clip model=muse-video-2 seconds=5 -->$0.31 at 720p<!-- prices:end -->. A 10-second clip costs <!-- prices:start clip model=muse-video-2 seconds=10 -->$0.62 at 720p<!-- prices:end -->. A 30-second clip costs <!-- prices:start clip model=muse-video-2 seconds=30 -->$1.85 at 720p<!-- prices:end -->.

### What does $10 buy?

About <!-- prices:start buys model=muse-video-2 usd=10 -->162 seconds at 720p<!-- prices:end -->. $10 is the smallest top-up.

### How do I get a Muse Video 2 API key?

Sign in at [loopling.ai](https://loopling.ai/developers/keys) with Google or an emailed link, make one top-up, and create a key. No waitlist and no contract. Then send `"model": "muse-video-2"` to `POST /v1/video/generations`.

### How many reference images does Muse Video 2 take?

Up to 20 in one request, as `reference_image_urls`. Name them `@Image1`, `@Image2`, … in the prompt, in the order of the list. They cost nothing extra.

### Can Muse Video 2 start from an image?

Yes: send it as `first_frame_url` and the clip opens on it. It takes no last frame, and a first frame and reference images never go in one request.

### How long can a Muse Video 2 clip be, and at what resolution?

4 to 30 seconds, in whole seconds, at `720p`, in six aspect ratios from `21:9` to `9:16`.

### Can I turn the sound off?

No. Every Muse Video 2 clip has sound, and `generate_audio: false` is refused.

### Can Muse Video 2 edit or extend a clip?

No. It makes new clips only. Seedance 2.6 does both, on the same key: [seedance-2.6-api](https://github.com/loopling-ai/seedance-2.6-api).

### Can I call Muse Video 2 from Python or ComfyUI?

Yes. From Python, send `POST /v1/video/generations` with `"model": "muse-video-2"` and poll the id it returns: the [Python quickstart](#python) above is the whole script, and the [Python guide](https://loopling.ai/developers/docs/python) has more. In ComfyUI, the loopling Video nodes ([comfyui-loopling-video](https://github.com/loopling-ai/comfyui-loopling-video)) list `muse-video-2` in their model dropdown and run on the same API key.

### Can I use my OpenAI, OpenRouter or fal code with Muse Video 2?

Yes. With the OpenAI SDK, change three lines: the address, the key and the model.

```python
import os

from openai import OpenAI

client = OpenAI(base_url="https://loopling.ai/v1", api_key=os.environ["LOOPLING_API_KEY"])
video = client.videos.create_and_poll(
    model="muse-video-2",
    prompt="A paper lantern drifting over a night harbour, slow dolly in",
    seconds="8",
    size="1280x720",
)
client.videos.download_content(video.id).write_to_file("lantern.mp4")
```

As pasted: 8 seconds at 720p, <!-- prices:start cost model=muse-video-2 resolution=720p seconds=8 -->$0.50<!-- prices:end -->. Code for [OpenRouter](https://github.com/loopling-ai/openai-compatible-video-api/blob/main/docs/openrouter-video-generation-alternative.md) or [fal](https://github.com/loopling-ai/openai-compatible-video-api/blob/main/docs/fal-ai-alternative-for-video-generation.md) changes two, the address and the key, and the model keeps its name.

## What you don't pay for

- A failed generation. It reads `failed` with `ink_charged: 0`.
- A deposit or a processing fee.
- Credit that expires. Yours doesn't.

Clips carry no watermark and are kept until you delete them.

## Same key, other models

<!-- prices:start siblings self=muse-video-2 -->
| Model | `model` | From, per second | Length | Code |
| --- | --- | ---: | --- | --- |
| Wan 3.0 | `wan-3.0` | $0.0770 at 720p | 4–15 s | [wan-3.0-api](https://github.com/loopling-ai/wan-3.0-api) |
| MAGI-2.5 | `magi-2.5` | $0.0770 at 1080p | 4–30 s | [Model page](https://loopling.ai/developers/models/magi-2.5) |
| PixVerse V7 | `pixverse-v7` | $0.0270 at 480p | 4–60 s | [pixverse-v7-api](https://github.com/loopling-ai/pixverse-v7-api) |
| Gemini Omni 1.2 Flash | `omni-1.2-flash` | $0.0535 at 720p | 3–15 s | [Model page](https://loopling.ai/developers/models/omni-1.2-flash) |
| Seedance 2.6 | `seedance-2.6` | $0.1690 at 720p | 4–30 s | [seedance-2.6-api](https://github.com/loopling-ai/seedance-2.6-api) |
| Seedance 2.6 Flash | `seedance-2.6-flash` | $0.0384 at 480p | 4–30 s | [seedance-2.6-api](https://github.com/loopling-ai/seedance-2.6-api) |
| Kling 4.5 | `kling-4.5` | $0.0295 at 480p | 3–45 s | [kling-4.5-api](https://github.com/loopling-ai/kling-4.5-api) |
| Kling 4.0 | `kling-4.0` | $0.0905 at 720p | 4–30 s | [kling-4.0-api](https://github.com/loopling-ai/kling-4.0-api) |
| Seedance 2.0 Mini | `seedance-2.0-mini` | $0.0270 at 480p | 4–15 s | [seedance-2.0-api](https://github.com/loopling-ai/seedance-2.0-api) |
| HappyWan | `happywan` | $0.0385 at 480p | 2–45 s | [happywan-api](https://github.com/loopling-ai/happywan-api) |
| MAGI-2 | `magi-2` | $0.0616 at 1080p | 4–30 s | [magi-2-api](https://github.com/loopling-ai/magi-2-api) |
| Seedance 2.5 Flash | `seedance-2.5-flash` | $0.0517 at 480p | 4–30 s | [seedance-2.5-api](https://github.com/loopling-ai/seedance-2.5-api) |
| Seedance 2.5 | `seedance-2.5` | $0.0775 at 480p | 4–30 s | [seedance-2.5-api](https://github.com/loopling-ai/seedance-2.5-api) |
| Seedance 2.0 | `seedance-2.0` | $0.0541 at 480p | 4–15 s | [seedance-2.0-api](https://github.com/loopling-ai/seedance-2.0-api) |
| Seedance 2.0 Fast | `seedance-2.0-fast` | $0.0375 at 480p | 4–15 s | [seedance-2.0-api](https://github.com/loopling-ai/seedance-2.0-api) |

All of them as ComfyUI nodes: [comfyui-loopling-video](https://github.com/loopling-ai/comfyui-loopling-video). The finished film from your script or a brief, on the same key: [loopling 1.1](https://github.com/loopling-ai/ai-film-generator-api). From [`/v1/models`](https://loopling.ai/v1/models), read on January 1, 2027.
<!-- prices:end -->

Images on the same key: Google's Nano Banana 3, from a prompt or up to 14 images of yours, at 1K, 2K or 4K: [nano-banana-3-api](https://github.com/loopling-ai/nano-banana-3-api).

---

loopling is an independent API provider, not affiliated with the models' makers.
