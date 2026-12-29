---
name: freellmapi
description: Run and use FreeLLMAPI, a local server that bundles the free tiers of many AI providers behind one OpenAI-compatible address. Use when the user asks for FreeLLMAPI, free AI models, a second opinion from a free model, or one endpoint for many providers.
---

# FreeLLMAPI

A self-hosted router (MIT, github.com/tashfeenahmed/freellmapi). The user adds free provider keys once;
each request goes to a free model that still has quota, and moves on to the next when one is full.
It is not a model itself and it does not give free access to Claude or ChatGPT.

## Commands
```bash
scripts/router.sh install   # download the checked version and build it (about 500 MB, needs Node 22.13+)
scripts/router.sh start     # http://127.0.0.1:3001, reachable from this machine only
scripts/router.sh status | log | stop
```
Files live in `~/.local/share/freellmapi`, outside the project. `.env` there holds the encryption key.

## First use
1. `install`, then `start`.
2. The user opens the dashboard, creates the account and pastes provider keys on the **Keys** page.
   Start with one or two, for example Google AI Studio or Groq.
3. The unified key is on that same page. Pass it as an environment variable, never in a file in git.

```bash
curl -s http://127.0.0.1:3001/v1/chat/completions -H "Authorization: Bearer $FREELLMAPI_KEY" \
  -H 'Content-Type: application/json' -d '{"model":"auto","messages":[{"role":"user","content":"Hi"}]}'
```

## Rules
- Never ask for or accept keys or passwords in the chat, and never commit them.
- Free providers may store prompts or train on them. Never send private photos, chats, names or other
  personal details. Ask before the first request that sends the user's own material.
- Do not run `setup-claude`, `connect_agent` or similar: they replace the model behind the agent.
- One account per provider, and follow its terms. Do not stack accounts to get around limits.
- Do not buy Premium. Everything here works without it.
- Do not open the port to the network (`HOST=0.0.0.0`).

## Cloud session
- The container is temporary: account, keys and data are gone when it is cleaned up.
- The dashboard on 127.0.0.1 cannot be opened from the user's phone.
- Every provider's host must be allowed in the environment's network settings.
- So for real use, run it on the user's own computer (desktop app or Docker, see the project's README).
