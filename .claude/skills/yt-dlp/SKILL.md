---
name: yt-dlp
description: Download video or audio from a URL with yt-dlp. Use only when the user gives a link and has the right to use the material (own uploads, licensed, public domain or Creative Commons).
---
# yt-dlp
Setup if `~/.venvs/media/bin/yt-dlp` is missing:
`python3 -m venv ~/.venvs/media && ~/.venvs/media/bin/pip install openai-whisper yt-dlp`

- List formats first: `~/.venvs/media/bin/yt-dlp -F URL`
- Best quality: `~/.venvs/media/bin/yt-dlp -f "bv*+ba/b" --merge-output-format mp4 -o "OUT/%(id)s.%(ext)s" URL`
- Do not bypass DRM, logins or network blocks. In the cloud session most video sites are blocked by network policy; ask the user to upload the file instead.
- Report the real resolution with ffprobe; never call an upscale 4K.
