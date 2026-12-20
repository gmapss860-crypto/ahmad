# ahmad

This repo hosts the [Banana Claude](https://github.com/AgriciDaniel/banana-claude) skill
(vendored under `.claude/skills/banana/`) — a Claude Code skill for generating and
editing images with Google's Gemini image models.

## Setup

The skill reads its Gemini API key **only** from the `GEMINI_API_KEY` environment
variable. It is never written to disk, never accepted as a command-line argument,
and never committed to this repo.

Before using the skill in a Claude Code session, set:

```bash
export GEMINI_API_KEY="your-key-here"
```

Then invoke the skill (`/banana` or ask Claude to use the banana skill) to generate
or edit images. Every paid Gemini request is planned first and requires your
explicit approval before it runs.

Get/rotate a key at [Google AI Studio](https://aistudio.google.com/apikey).

## Skill source

Vendored from `AgriciDaniel/banana-claude` (MIT licensed, see
`.claude/skills/banana/LICENSE`), standalone `skills/banana/` directory, version 3.0.0.

## Football edit pipeline
See [`football-edit/README.md`](football-edit/README.md): beat-synced, FFmpeg-based football edit pipeline plus CapCut build plan.
