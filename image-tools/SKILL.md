---
name: image-tools
description: Manipulate images from CLI — remove backgrounds (solid color), convert SVG to transparent PNG, resize, convert formats. Use when asked to remove background, make transparent, convert SVG to PNG, resize images, or generate favicons/icons. Triggers on "remove background", "transparent", "favicon", "SVG to PNG", "resize image", "quitar fondo", "fondo transparente".
---

# Image Tools

CLI image manipulation using sharp (Node.js). No heavy AI models needed.

## Script

```bash
node ~/clawd/skills/image-tools/scripts/img.mjs <command> <input> [options]
```

## Commands

### Remove solid background → transparent PNG
```bash
node ~/clawd/skills/image-tools/scripts/img.mjs rembg input.png \
  --color white|black|auto|#hex \
  --threshold 30 \
  --out /tmp/output.png
```
- `--color auto` samples corners to detect bg color
- `--threshold` controls tolerance (default 30, higher = more aggressive)
- Smooth edges with gradual alpha falloff

### SVG → PNG with transparency
```bash
node ~/clawd/skills/image-tools/scripts/img.mjs svg2png input.svg \
  --width 4096 \
  --out /tmp/output.png
```
- Preserves transparency (RGBA)
- Default width: 4096px

### Convert / resize
```bash
node ~/clawd/skills/image-tools/scripts/img.mjs convert input.jpg \
  --format png|jpg|webp \
  --width 1024 \
  --out /tmp/output.png
```

## ⚠️ Telegram transparency

Telegram compresses photos to JPEG (no transparency). To preserve PNG transparency, **send as document** using the Telegram Bot API directly:

```bash
BOT_TOKEN=$(cat /home/victoriano/.openclaw/openclaw.json | python3 -c "import json,sys; print(json.load(sys.stdin)['channels']['telegram']['botToken'])")
curl -s -X POST "https://api.telegram.org/bot${BOT_TOKEN}/sendDocument" \
  -F "chat_id=17462200" \
  -F "document=@/tmp/output.png" \
  -F "caption=Description here"
```

The `message` tool sends images as photos (JPEG compressed). Use the curl method above for transparent PNGs.
