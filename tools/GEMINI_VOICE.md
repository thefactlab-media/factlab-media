# Gemini voice template (Forgelore, After Lights Out, Wait What If)

All three channels narrate with `tools/gemini_tts.py`. Gemini TTS is NOT ElevenLabs: it reads the prompt text literally.
A style sentence pasted above the script, or a cue like `[whispering]`, `(pause)`, `{laughs}` or `*sighs*`, is read out loud.

How the script sends it (automatic, nothing to do by hand):
- `gemini_style` becomes ONE direction that ends in a colon, then the script, like Google's own examples:
  `Read aloud slowly, close to the mic, with dread:` then a blank line, then the story lines.
  Brackets, parentheses, quote marks, extra colons and "read only the text" sentences are dropped from the style.
- Every `[..]`, `(..)`, `{..}`, `<..>` and `*..*` cue is stripped from the script lines before sending.

How to write story.json:
- `gemini_style`: one plain sentence starting with "Read aloud ..." that says tone, pace and where to slow down or pause.
  No examples in brackets or quotes, no "read only the text, nothing else", no stage directions.
- `say` lines: plain spoken words only. NO ElevenLabs-style tags. Make pauses and emphasis with punctuation:
  full stops, commas, "...", a question mark, and the blank line between lines.
- Check what will be sent, without a key and without using quota: `python3 tools/gemini_tts.py <story dir> --show-prompt`.
  If it prints a NOTE about removed stage directions, remove them from story.json too so the Kokoro timing reference matches.
