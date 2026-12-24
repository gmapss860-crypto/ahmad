# Extra setup in a fresh cloud session

Tools installed outside this repository are gone in a new container. Run only what the skill in use needs.

- **effects** (56 effects): not stored here, its licence does not allow republishing. Clone `https://github.com/Vibha-Ramprakash/claude-video-effects`
  to `~/.claude/skills/effects`, `apt-get install -y libegl1 libgles2`, then `bash ~/.claude/skills/effects/scripts/setup.sh`.
  Its LICENSE file says non-commercial only; its README says paid work is fine. Ask the author before paid use.
- **rea-video**: in a new venv, `pip install "rea-video[ocr] @ git+https://github.com/JuneYaooo/rea-video"`. Add `--lang en` for English output.
- **video-analyzer**: OCR downloads language data from a host that the network blocks, and then the tool crashes.
  First `npm pack @tesseract.js-data/eng @tesseract.js-data/por`, and gunzip each `4.0.0_best_int/*.traineddata.gz`
  to `~/.cache/mcp-video-analyzer/tessdata/<lang>.traineddata`. Or use `--detail brief`.
- **video-perception**: needs the `claude-video-vision` MCP server from `.mcp.json`.
- **video-use**: transcription needs an ElevenLabs key; use the whisper skill when there is none.
- **watch**: `pip install yt-dlp`.
- **Remotion**: `npx remotion render ... --browser-executable=<chromium headless shell in /opt/pw-browsers>`.
  Remotion's own skills are not stored here (no licence file in their repository): `npx skills add remotion-dev/skills`.
- **video-doctrine**: the linter takes a composition path; its `--selftest` needs files from the source repository.
