#!/usr/bin/env python3
"""Read a story's narration as one piece and flag choppy, stitched-together writing.

Usage: python3 tools/script_flow_check.py <story dir>

Prints all lines[].say joined into one paragraph (read it as a whole), then warns about:
- fragments: sentences of 3 words or fewer (at most 2 allowed in the whole script),
- choppy runs: 3 or more short sentences (5 words or fewer) in a row,
- a low average sentence length (under 7 words),
- lines that are only numbers and nouns with no linking word.
See tools/SCRIPT_FLOW.md for the rules and the read-through questions.
Exit code 0 when clean, 1 when there are warnings (the build does not depend on it).
"""
import json, re, sys
from pathlib import Path

LINKS = {"so", "but", "because", "which", "then", "until", "and", "that", "when", "while", "after", "before",
         "since", "if", "or", "by", "now", "still", "even", "yet", "though", "instead", "worse", "meaning"}


def sentences(text):
    parts = re.split(r"(?<=[.!?])\s+|\.\.\.\s*", text.strip())
    return [p.strip() for p in parts if re.search(r"[A-Za-z0-9]", p)]


def words(s):
    return re.findall(r"[A-Za-z0-9']+", s)


def main():
    if len(sys.argv) < 2: sys.exit(__doc__)
    d = Path(sys.argv[1]); S = json.loads((d / "story.json").read_text())
    says = [l["say"].strip() for l in S["lines"]]
    print("WHOLE NARRATION (read it as one story):\n")
    print(" ".join(says), "\n")
    warns, sents = [], []
    for n, s in enumerate(says):
        for x in sentences(s): sents.append((n, x))
    frags = [(n, x) for n, x in sents if len(words(x)) <= 3]
    if len(frags) > 2:
        warns.append(f"{len(frags)} fragments (3 words or fewer; at most 2): " + "; ".join(f'line {n}: "{x}"' for n, x in frags))
    run = []
    for n, x in sents + [(None, "end of the script with enough words")]:
        if len(words(x)) <= 5: run.append((n, x)); continue
        if len(run) >= 3:
            warns.append("choppy run: " + " / ".join(f'line {m}: "{y}"' for m, y in run) + " (merge into full sentences)")
        run = []
    avg = sum(len(words(x)) for _, x in sents) / max(1, len(sents))
    if avg < 7: warns.append(f"average sentence is {avg:.1f} words (aim for 8-20): it will sound like separate sound bites")
    for n, s in enumerate(says):
        w = [x.lower() for x in words(s)]
        if len(w) >= 3 and not LINKS & set(w) and sum(x.isdigit() or x in NUMS for x in w) >= 2:
            warns.append(f'line {n} reads like a list of numbers: "{s}" (say what the numbers mean in one sentence)')
    print(f"{len(says)} lines, {len(sents)} sentences, {avg:.1f} words per sentence on average")
    for w in warns: print("WARN:", w)
    print("\nNow answer the read-through questions in tools/SCRIPT_FLOW.md before making the voice.")
    sys.exit(1 if warns else 0)


NUMS = set("one two three four five six seven eight nine ten eleven twelve twenty thirty forty fifty sixty seventy "
           "eighty ninety hundred thousand million billion".split())

if __name__ == "__main__":
    main()
