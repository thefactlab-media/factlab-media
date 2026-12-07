# factlab-media

## Gemini API
Always authenticate to `generativelanguage.googleapis.com` with `?key=$GEMINI_API_KEY`
in the URL, never the `x-goog-api-key` header (the environment proxy overwrites the
header with a stale secret -> 401). Don't print the key or request URLs.
Helper: `.claude/skills/gemini/scripts/gemini.py` (see `.claude/skills/gemini/SKILL.md`).
