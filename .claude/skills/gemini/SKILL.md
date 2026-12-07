---
name: gemini
description: Call Google's Gemini API (text, JSON, model list) from this project. Use whenever a task asks to use Gemini, or to fact-check, draft or research with Gemini. Always authenticates with the key in the URL (?key=), never a header.
---

# Gemini

## Auth rule (always)
Send `GEMINI_API_KEY` as the `?key=` URL parameter. Never use the `x-goog-api-key`
header or `Authorization`: this environment's proxy replaces that header with a stale
secret and every call fails with `401 ACCESS_TOKEN_TYPE_UNSUPPORTED`.

Never print the key, and never print or log a request URL (it contains the key).

## Quick use
```bash
python3 .claude/skills/gemini/scripts/gemini.py "prompt"
python3 .claude/skills/gemini/scripts/gemini.py -m gemini-2.5-pro -s "system text" --json "prompt"
python3 .claude/skills/gemini/scripts/gemini.py --list
```
From Python: `sys.path.insert(0, ".claude/skills/gemini/scripts"); from gemini import generate`.

## Raw curl
```bash
curl -s -X POST "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key=$GEMINI_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"contents":[{"parts":[{"text":"..."}]}]}'
```
The same `?key=` pattern applies to every endpoint (TTS, images, embeddings, files).
