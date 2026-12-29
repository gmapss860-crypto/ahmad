---
name: whisper
description: Transcribe or subtitle speech from a local audio or video file with OpenAI Whisper, with word timings. Use for transcripts, captions, SRT/VTT or finding when words are said.
---
# Whisper
Setup if `~/.venvs/media/bin/whisper` is missing:
`python3 -m venv ~/.venvs/media && ~/.venvs/media/bin/pip install openai-whisper yt-dlp`

Run: `~/.venvs/media/bin/whisper FILE --model small --language nl --word_timestamps True --output_format all --output_dir OUT --fp16 False`

- The first run downloads the model from `openaipublic.azureedge.net`; the network must allow that host.
- Songs and rap transcribe poorly. Treat the result as a draft and have the user check it before any words go on screen.
