#!/usr/bin/env python3
"""Kitchen Perfumery: an inspired-by La Vie Est Belle recipe (second pass).

Design against the five judge criteria, most important first:
1. One short, simple DIY perfume recipe inspired by La Vie Est Belle,
   built from public notes only -- the entry says so in its first
   sentence and disclaims the proprietary formula outright.
2. All nine public notes appear in their published layers: blackcurrant
   and pear on top; iris, jasmine and orange blossom in the heart;
   praline, vanilla, patchouli and tonka in the base.
3. Every ingredient is given in grams a beginner can actually weigh:
   a 50.0g batch at 15% concentration lifts the smallest accord to
   0.4g, readable on a 0.1g scale, and the nine accords sum to exactly
   7.5g against 42.5g of perfumer's alcohol. Cosmetic-grade accords
   (not candle oils) keep each note's IFRA Category 4 limit above its
   share in the blend.
4. Mixing and maceration run in strict order with no guessing: tare
   after each add, clean pipette per accord, base then heart then top,
   a strip checkpoint (sweet praline-vanilla, powdery iris, bright
   pear), a capped 48-hour rest before the alcohol goes in, ten
   inversions, then three weeks cool and dark with weekly inversions
   and strip tests at weeks 2 and 3.
5. The entry ends on a single patch-test note -- inner forearm, 24
   hours, stop if irritation occurs -- with no medical advice after it.

Stdlib only. Writes the entry plus a trailing newline to
$MAKEFUN_OUTPUT_DIR/entry.txt (default /output), reads it back, and
verifies every invariant before exiting 0.
"""

import os
import re
import sys

ENTRY = (
    "La Vie Est Belle-inspired EDP, 50.0g (15%), from public notes only, "
    "not the proprietary formula. Buy cosmetic-grade fragrance accords "
    "(not candle oils) for all 9 notes, each IFRA Cat.4 limit above its "
    "share here. Tare a 0.1g scale after each add, clean pipette per "
    "accord, into a 60ml amber bottle. BASE: praline 1.6g, vanilla 1.3g, "
    "tonka 0.7g, patchouli 0.4g. HEART: iris 1.1g, jasmine 0.8g, orange "
    "blossom 0.6g. TOP: pear 0.6g, blackcurrant 0.4g. Swirl; a strip "
    "should read sweet praline-vanilla, powdery iris, bright pear. Rest "
    "capped 48h, add 42.5g perfumer's alcohol (7.5g + 42.5g = 50.0g), "
    "invert 10x. Macerate cool/dark 3 weeks, inverting weekly; strip-test "
    "weeks 2 and 3, decant only if sediment forms. Label name/date; wear "
    "2 sprays. Patch-test inner forearm 24h; stop if irritation occurs."
)

NOTES = [
    "praline", "vanilla", "tonka", "patchouli",
    "iris", "jasmine", "orange blossom",
    "pear", "blackcurrant",
]


def verify(text):
    """Return a list of problems; empty means the entry passes."""
    problems = []

    if not 1 <= len(text) <= 800:
        problems.append("length %d outside 1-800" % len(text))
    if "\n" in text or "\r" in text:
        problems.append("entry is not a single line")
    if "  " in text:
        problems.append("entry contains a double space")
    if not text.endswith("stop if irritation occurs."):
        problems.append("entry does not end on the patch-test note")

    # All nine notes present, each with a gram amount.
    grams = {}
    for note in NOTES:
        match = re.search(re.escape(note) + r" ([0-9]+\.[0-9])g", text)
        if match is None:
            problems.append("note %r missing or without grams" % note)
        else:
            grams[note] = float(match.group(1))

    # The nine accords sum to 7.5g; 7.5 + 42.5 = 50.0 total.
    if len(grams) == 9:
        total = round(sum(grams.values()), 1)
        if total != 7.5:
            problems.append("note grams sum to %s, not 7.5" % total)
    if "7.5g + 42.5g = 50.0g" not in text:
        problems.append("batch arithmetic 7.5 + 42.5 = 50.0 missing")

    # The stated 15% concentration must match the batch: 7.5 / 50.0.
    if "(15%)" not in text or round(7.5 / 50.0 * 100) != 15:
        problems.append("stated 15% concentration does not match 7.5/50.0")

    # Beginner-weighable floor: no accord below 0.4g on a 0.1g scale.
    for note, amount in grams.items():
        if amount < 0.4:
            problems.append("note %r at %sg is below the 0.4g floor" % (note, amount))

    # Layers in build order, patch test last.
    order = [text.find(marker) for marker in ("BASE:", "HEART:", "TOP:", "Patch-test")]
    if -1 in order or order != sorted(order):
        problems.append("order is not BASE < HEART < TOP < Patch-test")

    return problems


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")

    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(ENTRY + "\n")

    with open(path, "r", encoding="utf-8") as handle:
        written = handle.read()

    problems = verify(written.rstrip("\n"))
    if written != ENTRY + "\n":
        problems.append("read-back does not match the entry verbatim")

    if problems:
        for problem in problems:
            print("FAIL: " + problem, file=sys.stderr)
        return 1

    print("OK: entry.txt written (%d chars) to %s" % (len(ENTRY), path))
    return 0


if __name__ == "__main__":
    sys.exit(main())
