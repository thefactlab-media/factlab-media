# Script flow: one story, not stitched sentences (Forgelore, After Lights Out, Wait What If)

Added 2026-12-19 after review of the 2026-12-17/18 videos. The narration came out like an AI comedy sketch: short
fragments joined one after another, with no thread between them. For example:
- Forgelore, Raising Chicago: "Five days. Four feet, eight inches." / "About thirty-five thousand tons. More than twenty
  thousand cars." These are number lists, not sentences. It also ended "Small detail. Big failure." on a story that was
  not a failure.
- Wait What If, dog-sized ants: line 0 says "Gus's sandwich just left", line 3 says "Your sandwich is safe", and the last
  line asks "Gus, where did your sandwich go?" The running gag contradicts itself and the facts in between ignore it.

Every line gets its own audio clip with a gap after it, and every full stop gets a pause. A script made of fragments
sounds like a string of separate sound bites. The fix is in the writing.

## How to write it

1. **Write the narration first as ONE paragraph**, the way you would tell it out loud to a friend in one go. Only then
   cut it into lines, at natural breath points. Do not write line by line.
2. **Every line carries on from the line before.** Use the small words people use when they tell a story: so, but,
   because, which meant, then, until, that's why, and, by the time. If a line could be moved to another place in the
   script without anyone noticing, it is not connected.
3. **Full sentences.** Most sentences 8-20 words, with a subject and a verb. No strings of fragments or bare numbers
   ("Five days. Four feet. Thirty-five thousand tons."). Put the numbers inside a sentence that says what they mean:
   "For five days, six hundred men turned six thousand jackscrews, and the whole block rose four feet eight inches."
   At most 2 short punch fragments in the whole script (for example the hook's sting and the end line).
4. **One thread.** Everything set up early (a character, an object, a question, a gag) must stay consistent and be paid
   off. Nothing is paid off that was never set up. No character or object appears once and vanishes.
5. **It must make sense with your eyes closed.** No line that only works if you can see the picture.
6. **The ending fits the story that was actually told.** Forgelore: "Small detail. Big failure." only for a real failure;
   an everyday secret gets "Small detail. Big difference."; an engineering triumph (like Raising Chicago) gets a closing line
   that fits it instead of either.
7. Channel notes:
   - **Wait What If:** the jokes come out of the fact being explained, not pasted between facts. At most one running gag,
     set up in line 0 and paid off in the last line, and every line in between keeps it consistent.
   - **After Lights Out:** one narrator, one tense, one chain of cause and effect from the first line to the last. Each
     scare is caused by the line before it.
   - **Forgelore:** facts arrive as the story moves forward (this happened, so this, which meant this), not as a list.
8. **gemini_style:** ask for one continuous telling, pausing only where the story turns. Never ask for "a full stop of
   silence between lines" or a pause after every line.

## Sound like a person, not AI slop (added 2026-12-19, every channel)

A real narrator talks to one person. Read every line in your head and ask: would a real person say this exact sentence
to a friend? If not, rewrite it.

Do:
- Use contractions (it's, didn't, they'd, you're, that's). A script with none sounds like a robot reading a card.
- Plain words and concrete details (the street, the smell, the exact number, what someone actually did), not vague drama
  ("something terrifying", "everything changed", "nothing would ever be the same").
- Vary sentence length the way people talk; some sentences run on with "and", some are short. Short is fine, chopped is not.
- Reactions come from the moment and are said once, in a full sentence ("Gus did not enjoy that." not "Rude.").

Never (these are AI tells; tools/script_flow_check.py flags them):
- Stock lines: "here's the thing", "here's the kicker", "here's where it gets", "turns out", "plot twist", "spoiler",
  "let that sink in", "and that's not all", "but that's not all", "what if I told you", "little did they know",
  "the rest is history", "buckle up", "mind-blowing", "wild, right", "science is wild/weird", "nature said no",
  "yeah, no", "imagine this", "in a world where", "fun fact", "you won't believe", "the answer might surprise you",
  "make it make sense", "it's giving", "and honestly?", "game changer", "changed everything forever".
- Formula shapes: "Not X. Not Y. Just Z."; "It's not X. It's Y."; a question answered with a one-word sentence
  ("So a dog-sized ant? Wobbly."); three short sentences in a row ("Cold. Dark. Silent."); a one-word reaction line
  ("Rude." "Phew." "Yikes.").
- Describing the picture ("as you can see") or ending on a moral ("and that's why we should always...").

## Read-through check (every video, after writing story.json, BEFORE the voice)

1. Run `python3 tools/script_flow_check.py <story dir>`. It prints the whole narration as one paragraph and flags
   fragments, choppy runs of short sentences and a low average sentence length. Fix every WARN, or have a clear reason.
2. Read the printed paragraph top to bottom as a viewer who sees nothing, and answer these in your notes (not in a file):
   - What is the story, in one sentence?
   - Does every line follow from the one before it?
   - Is anything set up and not paid off, or paid off without being set up? Does any gag or detail contradict itself?
   - Is any sentence just a number, a noun or a list?
   - Would a real person say every sentence like this out loud? Any stock AI line or formula shape from the list above?
   - Does the ending fit the story that was told?
3. If any answer fails, rewrite (merge fragments, add the joining words, cut the stray joke or fact), run the check again
   and read again. Only then make the voice. Keep `cap` equal to `say` plus highlights after any rewrite.
