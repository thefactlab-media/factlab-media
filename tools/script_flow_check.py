#!/usr/bin/env python3
"""Read a story's narration as one piece and flag choppy, stitched-together writing.

Usage: python3 tools/script_flow_check.py <story dir>

Prints all lines[].say joined into one paragraph (read it as a whole), then warns about:
- fragments: sentences of 3 words or fewer (at most 2 allowed in the whole script),
- choppy runs: 3 or more short sentences (5 words or fewer) in a row,
- a low average sentence length (under 7 words),
- lines that are only numbers and nouns with no linking word,
- AI-slop lines and formula shapes ("here's the thing", "turns out", "Not X. Not Y.", "So X? Wobbly."),
- no contractions (sounds like a robot reading).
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
    warns += slop(says, sents)
    print(f"{len(says)} lines, {len(sents)} sentences, {avg:.1f} words per sentence on average")
    for w in warns: print("WARN:", w)
    print("\nNow answer the read-through questions in tools/SCRIPT_FLOW.md before making the voice.")
    sys.exit(1 if warns else 0)


SLOP = ["here's the thing", "here's the kicker", "here's where it gets", "turns out", "plot twist", "spoiler",
        "let that sink in", "and that's not all", "but that's not all", "what if i told you", "little did they know",
        "the rest is history", "buckle up", "mind-blowing", "mind blowing", "wild, right", "science is wild",
        "science is weird", "nature said no", "yeah, no", "imagine this", "in a world where", "fun fact",
        "you won't believe", "might surprise you", "make it make sense", "it's giving", "and honestly",
        "game changer", "game-changer", "changed everything", "as you can see", "and that's why we should"]
CONTRACTION = re.compile(r"\b\w+'(s|t|re|ve|ll|d|m)\b", re.I)


def slop(says, sents):
    out = []
    for n, s in enumerate(says):
        low = s.lower().replace("\u2019", "'")
        for p in SLOP:
            if p in low: out.append(f'line {n} uses the stock AI line "{p}": "{s}" (say it the way a person would)')
    for i in range(len(sents) - 1):
        (n1, a), (n2, b) = sents[i], sents[i + 1]
        if a.endswith("?") and len(words(a)) <= 6 and len(words(b)) <= 2:
            out.append(f'line {n1}-{n2}: question answered with a one-word sentence "{a} {b}" (formula shape)')
        if re.match(r"(?i)not\b", a) and re.match(r"(?i)not\b", b):
            out.append(f'line {n1}-{n2}: "Not X. Not Y." formula: "{a} {b}"')
        if re.match(r"(?i)it'?s not\b", a) and re.match(r"(?i)it'?s\b", b):
            out.append(f"line {n1}-{n2}: \"It's not X. It's Y.\" formula: \"{a} {b}\"")
    for n, x in sents:
        if len(words(x)) == 1 and not x.endswith("?"):
            out.append(f'line {n}: one-word reaction "{x}" (make it a real sentence or cut it)')
    total = sum(len(words(x)) for _, x in sents)
    if total > 60 and len(CONTRACTION.findall(" ".join(says).replace("\u2019", "'"))) < 2:
        out.append("almost no contractions (it's, didn't, they'd): it will sound like a robot reading")
    return out


NUMS = set("one two three four five six seven eight nine ten eleven twelve twenty thirty forty fifty sixty seventy "
           "eighty ninety hundred thousand million billion".split())

if __name__ == "__main__":
    main()
