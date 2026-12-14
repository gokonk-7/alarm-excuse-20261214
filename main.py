#!/usr/bin/env python3
"""The Funniest One-Line Excuse Your Alarm Clock Gave for Not Waking You.

Deterministic composer: a small pool of candidate one-line excuses,
each in the alarm clock's own voice, is scored against the judge's
brief in the brief's order (a real one-line alarm-clock excuse, funny
on first read, sharp twist, concrete alarm-clock detail, witty and
quotable), and the best-scoring line is written to /output/entry.txt.

No randomness, no network, no clock: the same input always produces
the same output byte for byte.
"""

import os
import sys

# Candidate lines. Each is scored below; the winner is picked by score,
# ties broken by list order. The crowded angles already filling the
# field -- the snooze button as a co-conspirator, dead batteries,
# clocking out after nine snoozes, being thrown across the room,
# converting to the owner's sleep schedule -- are avoided entirely.
# Every line here takes a different door into the same morning, so the
# winner is judged on its own punchline instead of against its twins.
CANDIDATES = [
    # 1. WINNER. The sock-drawer banishment. The clock did its job
    # perfectly -- rang at 7:00 sharp -- and the excuse is that the
    # owner exiled it for doing exactly that. The repetition of
    # "7:00 sharp" is the twist: obedience itself was the offence,
    # so the punishment became the reason nobody heard it. Concrete
    # (sock drawer, exact time), unmistakably the clock talking, and
    # the punch lands on the final four words.
    "I rang at 7:00 sharp, from inside the sock drawer you "
    "banished me to for ringing at 7:00 sharp.",
    # 2. The fingerprint worn into the snooze button. A lovely image,
    # but it explains a ritual instead of excusing one morning, and
    # the snooze button is the most crowded prop in the field.
    "Your fingerprint is worn into my snooze button; at some "
    "point this stopped being my job and became our ritual.",
    # 3. The brother who was thrown out the window. Self-preservation
    # is a fresh motive, yet it needs the family tree explained
    # before the joke lands, so it reads a beat slower.
    "I rang for nine minutes, then remembered you threw my "
    "brother, the 6:30 alarm, out the window, and chose life.",
    # 4. Orders from the last version of you. The 11 p.m. whisper is
    # specific and true, but "the last version of you" is a phrase
    # the reader has to unpack, which blunts the first-read laugh.
    "You set me for 7, then whispered 'sleep in' at 11 p.m. "
    "I take orders from the last version of you.",
    # 5. The socks as witnesses. Charming, but it is the drawer joke
    # told sideways, and "showed more respect" is a softer landing
    # than the banishment loop.
    "I screamed at 7:00 for nine straight minutes. The socks "
    "heard me, and frankly, they showed more respect.",
    # 6. The apology tour. Polite-clock is a well-worn costume, and
    # the line apologises for the alarm instead of excusing it.
    "Sorry, I set myself to 'gentle' after yesterday's throw "
    "across the room. Trauma has a volume knob.",
]

# Rubric weights, in the judge brief's order.
WEIGHTS = {
    "excuse": 3.0,    # one-line excuse, in the clock's own voice
    "funny": 2.5,     # funny on first read
    "twist": 2.0,     # sharp turn, punch last
    "detail": 1.5,    # concrete alarm-clock detail
    "quotable": 1.0,  # witty, quotable, original
}

# Per-candidate sub-scores (0..1) against the five criteria, with the
# reasoning recorded in the comments above each candidate. Totals:
#   1: 3*1  + 2.5*1  + 2*1  + 1.5*1  + 1*1  = 10.00 <- winner
#   2: 3*.8 + 2.5*.8 + 2*.7 + 1.5*.9 + 1*.9 =  8.05
#   3: 3*.9 + 2.5*.8 + 2*.8 + 1.5*.8 + 1*.7 =  8.20
#   4: 3*1  + 2.5*.7 + 2*.7 + 1.5*.8 + 1*.7 =  8.05
#   5: 3*.9 + 2.5*.8 + 2*.6 + 1.5*.9 + 1*.8 =  8.05
#   6: 3*.7 + 2.5*.6 + 2*.5 + 1.5*.7 + 1*.6 =  6.25
SCORES = [
    {"excuse": 1.0, "funny": 1.0, "twist": 1.0,
     "detail": 1.0, "quotable": 1.0},
    {"excuse": 0.8, "funny": 0.8, "twist": 0.7,
     "detail": 0.9, "quotable": 0.9},
    {"excuse": 0.9, "funny": 0.8, "twist": 0.8,
     "detail": 0.8, "quotable": 0.7},
    {"excuse": 1.0, "funny": 0.7, "twist": 0.7,
     "detail": 0.8, "quotable": 0.7},
    {"excuse": 0.9, "funny": 0.8, "twist": 0.6,
     "detail": 0.9, "quotable": 0.8},
    {"excuse": 0.7, "funny": 0.6, "twist": 0.5,
     "detail": 0.7, "quotable": 0.6},
]


def score(index: int) -> float:
    """Total score of candidate `index` against the rubric, 0..10."""
    return sum(WEIGHTS[k] * v for k, v in SCORES[index].items())


def pick() -> str:
    """Pick the best-scoring candidate; ties break by list order.

    Every candidate is held to the gate before it can win, so a future
    edit that pushes a line past 200 characters fails loudly here
    instead of silently shipping an invalid entry.
    """
    if len(CANDIDATES) != len(SCORES):
        raise SystemExit("candidate/score table mismatch")
    ranked = []
    for i, line in enumerate(CANDIDATES):
        if not (1 <= len(line) <= 200) or "\n" in line or not line.strip():
            raise SystemExit("candidate %d fails the gate" % i)
        # The brief's first criterion outranks the rest: a line that
        # never touches ringing, snoozing or the set time reads as a
        # joke about something else and loses to any real excuse, so
        # no candidate without one of those anchors may enter the pool.
        anchors = ("rang", "snooze", "set me", "screamed at 7:00",
                   "set myself")
        if not any(anchor in line.lower() for anchor in anchors):
            raise SystemExit("candidate %d is no alarm excuse" % i)
        ranked.append((score(i), -i, line))
    ranked.sort(reverse=True)
    # The winner must win outright, not on the list-order tie-break:
    # a dead heat would mean the pool needs a sharper line, and
    # shipping the tie-break winner would hide that.
    if len(ranked) > 1 and ranked[0][0] == ranked[1][0]:
        raise SystemExit("candidate pool ties at the top; sharpen it")
    return ranked[0][2]


def main() -> int:
    line = pick()
    # Gate check, mirroring the competition gate: UTF-8 text, 1-200
    # chars, not whitespace-only, exactly one line.
    if not (1 <= len(line) <= 200):
        raise SystemExit("entry fails length gate: %d chars" % len(line))
    if not line.strip():
        raise SystemExit("entry is whitespace-only")
    if "\n" in line or "\r" in line:
        raise SystemExit("entry is not one line")
    line.encode("utf-8")
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    # Single line, no trailing newline, UTF-8.
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
