#!/bin/bash
# Needs LOOPLING_API_KEY, curl and jq.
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
    -H "Authorization: Bearer $LOOPLING_API_KEY") || continue
  case "$R" in *429|*5??) continue ;; esac
  s=$(printf '%s' "${R%???}" | jq -r '.error.message // .status')
done
[ -z "$ID" ] || [ "$s" = succeeded ] || echo "Generation $ID ended: ${s:-$R}"

[ "$s" = succeeded ] && curl -fL https://loopling.ai/v1/video/generations/$ID/content \
  -H "Authorization: Bearer $LOOPLING_API_KEY" \
  -o ferry.mp4
