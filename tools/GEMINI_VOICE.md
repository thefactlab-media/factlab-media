# Gemini voice template (Forgelore, After Lights Out, Wait What If)

All three channels narrate with `tools/gemini_tts.py`. Gemini TTS is NOT ElevenLabs: it reads the prompt text literally.
A style sentence pasted above the script, or a cue like `[whispering]`, `(pause)`, `{laughs}` or `*sighs*`, is read out loud.
The TTS models also refuse a separate system instruction ("Developer instruction is not enabled for this model").

How the script sends it (automatic, nothing to do by hand), in Google's director's-notes layout:

```
# AUDIO PROFILE: a narrator telling a short horror story late at night

### DIRECTOR'S NOTES
Style: <gemini_style, cleaned>.
Only the transcript below is spoken.

#### TRANSCRIPT
<the story lines, a blank line between them>
```

- The AUDIO PROFILE line is set per channel from the story folder: After Lights Out = horror narrator late at night,
  Wait What If = lively, funny narrator, Forgelore = documentary narrator.
- Test on 2026-12-09 (gemini-3.8-flash-tts, voice Achernar, the same two paragraphs):
  script alone 13.0 s; the old "style ending in a colon" prompt 29.5 s (it read the style aloud); this layout 13.9 s,
  and a listen confirmed it reads the story only.
- Brackets, parentheses, quote marks, colons and "read only the text" sentences are dropped from the style.
- Every `[..]`, `(..)`, `{..}`, `<..>` and `*..*` cue is stripped from the script lines before sending.
- If the style is still read aloud, `trim_spoken_instructions` cuts it from line 1 and prints a WARNING.

How to write story.json:
- `gemini_style`: one plain sentence that says tone, pace and where to slow down or pause.
  No examples in brackets or quotes, no "read only the text, nothing else", no stage directions.
- `say` lines: plain spoken words only. NO ElevenLabs-style tags. Make pauses and emphasis with punctuation:
  full stops, commas, "...", a question mark, and the blank line between lines.
- Check what will be sent, without a key and without using quota: `python3 tools/gemini_tts.py <story dir> --show-prompt`.
  If it prints a NOTE about removed stage directions, remove them from story.json too so the Kokoro timing reference matches.
