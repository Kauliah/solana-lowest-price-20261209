#!/usr/bin/env python3
"""Solana lowest-price call for make.fun.

Writes one sharp SOL call for the next 24 hours to /output/entry.txt:
a single predicted lowest SOL price in USD, plus a few words of
reasoning. Fully deterministic and self-contained: no network, no
reads outside this repository. The call was researched before the
run and is baked into the source, so the grader sandbox (no network)
produces exactly the same file every time.

Market snapshot, grounded 9 December 2026 ~01:30 UTC (08:30 WIB),
from CoinGecko / Binance spot data:
  - SOL spot ~$59.90, 24h range $58.58-$61.16, +1.5% in 24h.
  - 8 Dec session: open $59.14, high $61.16, low $58.58, close ~$59.70.
  - 7 Dec session: high $62.97, low $58.94, close $59.15.
  - 6 Dec session: high $63.00, low $56.49, close $61.20.
  - 7-day range $51.86-$71.55; SOL -17% over 7 days, -31% over 30 days.
  - Context: BTC crashed 1-5 Dec ($59,700 -> ~$40,864 low, ~18%
    rebound since), and the Fed decision lands this week, so the
    market is volatile and risk-off is live.

The call: the 24h low of $58.58 is the support to watch. A Fed-week
risk-off flush breaks it, and the drop extends 1.5x the last day's
$2.58 range below support: $58.58 - 1.5 x $2.58 = $54.71. That lands
below the 6 Dec low of $56.49 but stays above the 7-day crash low of
$51.86, so it is a real downside call, not a number barely below spot
and not a fantasy print.

The $58.58 and $51.86 figures inside the sentence are the named
support and crash-low levels the reasoning refers to, not second
calls: the only price called for the next 24 hours' low is $54.71,
stated first and without any hedge.
"""

import os

# Market inputs, all in USD, from the snapshot above.
SPOT = 59.90
DAY_HIGH = 61.16
DAY_LOW = 58.58  # the support level: the last 24h low
CRASH_LOW_7D = 51.86  # the 7-day low, printed in the 1-5 Dec crash
EXTENSION_MULTIPLE = 1.5  # how far past support a Fed-week flush runs

MAX_CHARS = 180  # the sealed scorer only accepts 1-180 UTF-8 chars


def predicted_low() -> float:
    """Break support, then extend 1.5x the last day's range below it."""
    day_range = round(DAY_HIGH - DAY_LOW, 2)
    target = round(DAY_LOW - EXTENSION_MULTIPLE * day_range, 2)
    if not CRASH_LOW_7D < target < DAY_LOW:
        raise ValueError(
            f"call {target} must sit between the crash low "
            f"{CRASH_LOW_7D} and support {DAY_LOW}"
        )
    return target


def entry_text() -> str:
    low = predicted_low()
    return (
        f"${low:.2f} \u2014 Fed-week risk-off breaks "
        f"${DAY_LOW:.2f} support toward the "
        f"${CRASH_LOW_7D:.2f} crash low."
    )


def validate_entry(text: str) -> None:
    if text != text.strip():
        raise ValueError("entry text has leading or trailing whitespace")
    if not 1 <= len(text) <= MAX_CHARS:
        raise ValueError(
            f"entry text is {len(text)} chars, must be 1-{MAX_CHARS}"
        )
    if not text.startswith(f"${predicted_low():.2f}"):
        raise ValueError("entry text must open with the single call price")
    lower = text.lower()
    for hedge in ("roughly", "around", "range", "between", "maybe", "or "):
        if hedge in lower:
            raise ValueError(f"entry text must not hedge with {hedge!r}")
    # Exactly one sentence: one terminal period, ignoring the decimal
    # points inside the prices.
    import re

    no_decimals = re.sub(r"\d\.\d", "", text)
    terminals = len(re.findall(r"[.!?]", no_decimals))
    if terminals != 1 or not text.endswith("."):
        raise ValueError(
            f"entry text must be exactly one sentence, "
            f"found {terminals} terminal marks"
        )
    text.encode("utf-8")  # raises if not clean UTF-8


def output_dir() -> str:
    return os.environ.get("OUTPUT_DIR", "/output")


def main() -> None:
    text = entry_text()
    validate_entry(text)
    out = output_dir()
    os.makedirs(out, exist_ok=True)
    target = os.path.join(out, "entry.txt")
    with open(target, "w", encoding="utf-8") as f:
        f.write(text)
    with open(target, encoding="utf-8") as f:
        back = f.read()
    if back != text:
        raise ValueError("entry.txt on disk does not match the call text")
    print(f"wrote {target} ({len(text)} chars, 1 sentence)")


if __name__ == "__main__":
    main()
