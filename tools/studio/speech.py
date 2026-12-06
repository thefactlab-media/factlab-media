"""Make narration text sound natural for the Kokoro voice.

say_like_a_person("In 1999 NASA lost $125 million") ->
"In nineteen ninety-nine NASA lost 125 million dollars"
"""
import re

ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()
UNIT_AFTER = r"\s*(?:m|km|ft|feet|metres|meters|kg|tonnes|tons|people|%|percent|mph|km/h|dollars)\b"


def two(n):
    if n < 20:
        return ONES[n]
    t, o = divmod(n, 10)
    return TENS[t] + ("" if o == 0 else "-" + ONES[o])


def year_words(y):
    if 2000 <= y <= 2009:
        return "two thousand" + ("" if y == 2000 else " " + ONES[y - 2000])
    hi, lo = divmod(y, 100)
    if lo == 0:
        return two(hi) + " hundred"
    if lo < 10:
        return two(hi) + " oh " + ONES[lo]
    return two(hi) + " " + two(lo)


def say_like_a_person(text):
    # $125 million -> 125 million dollars ; $40 -> 40 dollars
    text = re.sub(r"(\ba\s+)?\$(\d[\d,.]*)\s*(million|billion|thousand|trillion)?",
                  lambda m: f"{m.group(1) or ''}{m.group(2)} {m.group(3) + ' ' if m.group(3) else ''}{'dollar' if m.group(1) else 'dollars'}", text)
    # years: 4-digit 1100-2099 that are not followed by a unit and have no comma
    def yr(m):
        y = int(m.group(1))
        return year_words(y) if 1100 <= y <= 2099 else m.group(1)
    text = re.sub(r"(?<![\d,.])(1[1-9]\d\d|20\d\d)(?!\d)(?![,.]\d)(?!" + UNIT_AFTER + ")", yr, text)
    # decimals: 4.45 -> four point four five
    text = re.sub(r"\b(\d+)\.(\d+)\b", lambda m: f"{m.group(1)} point " + " ".join(ONES[int(c)] for c in m.group(2)), text)
    text = text.replace("%", " percent")
    return text


if __name__ == "__main__":
    for s in ["In 1999 NASA lost a $125 million spacecraft.", "Launched in December 1998, it flew 226 km.",
              "The Empire State Building, 1,250 ft, opened in 1931.", "One pound is 4.45 newtons.", "In 2026 and 2008 and 1905."]:
        print(say_like_a_person(s))
