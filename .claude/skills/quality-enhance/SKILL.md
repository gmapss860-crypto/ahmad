---
name: quality-enhance
description: Make photos and video clips sharper and larger on this machine, free and offline - upscale to 2K/4K, clean compression and noise, merge neighbouring frames, keep faces recognisable. Use when the user asks for better quality, enhance, upscale, HD/4K, sharper or less blurry photos, clips or edits, and on every weak photo or clip before it goes into an edit.
---

# Quality enhance

```bash
python scripts/enhance.py in.jpg out.png --long 3840       # photo
python scripts/enhance.py in.mp4 out.mp4 --long 2560       # clip; audio and frame rate stay
python scripts/enhance.py in.mp4 test.mp4 --start 2 --end 2.3   # always test a piece first
```

Needs Python 3.10+ with `numpy opencv-python onnxruntime onnx`, and ffmpeg. The Real-ESRGAN weights download
once from GitHub to `~/.cache/quality-enhance` and are converted without torch.

## What it does
1. Clips: lines up two frames on each side within the same shot and merges them (real detail, less block noise).
2. Runs Real-ESRGAN: `x4plus` for photos, `general` for video (faster and steadier).
3. Mixes it with a plain enlargement (`--strength .75`), keeps the source colours, sharpens lightly.
4. Finds faces and lowers the network share there. The network redraws small blurry faces into someone else:
   seen in tests at 4x. Never raise `--face` for a real person without comparing with the source.

## Which settings
| Case | Settings |
|---|---|
| Good photo, a bit small | default |
| Noisy or heavily compressed | `--denoise .8` (video model only) |
| Looks plastic or over-sharp | `--strength .5 --sharpen .1` |
| Text, logos, paintings, stadium | `--strength .9` |
| Fast motion with ghost edges | `--no-fuse` |

## Working rules
- Enhance the original clips BEFORE cutting and adding effects. Never enhance twice.
- Only enhance the seconds the edit uses. Four CPU cores need about 5 s per 720p frame: 10 s at 30 fps is about 25 min.
  Run it in the background. A photo takes seconds to a few minutes.
- Compare source and result side by side at 100%, above all faces and shirt letters. Show the user.
- Be honest: this cleans and sharpens, it does not bring back detail that was never recorded. A better source wins.

## Against the plastic look
- Finish from the `esrgan-4k-upscale` skill: light moving grain on the final export (`noise=c0s=4:c0f=t+u` after `format=yuv420p`).
  Do not blend the source in again: `enhance.py` already mixes in 25%, more makes it soft (tested side by side).
- Fast setting for video: feed the network a smaller frame (about .56x), twice as fast, almost no visible difference on soft 1080p.
- `video2x` needs a graphics card with Vulkan and uses the same models: only useful on a gaming PC.
- `image-upscaling` (inference.sh) needs an account and sends the files to their server: only when the user asks.

## Paid or other options (only when the user asks, and after naming the cost)
- Topaz API (`TopazLabs/topaz-mcp`): paid key, files go to Topaz.
- VideoUpscaler (`arkyu2077/ai-video-upscaler`): paid API, 1-3 credits per second, files go to their server.
- On a Windows PC with a graphics card: Vynoriq Enhance (`vynoriq/vynoriq-enhance`), free and offline, 4K and 60 fps.
- Topaz Video AI on the user's own computer: `dannymaaz/topaz-video-ai-mcp`.

Credits: Real-ESRGAN by Xintao Wang (BSD-3-Clause), YuNet face detector from OpenCV Zoo (MIT).
