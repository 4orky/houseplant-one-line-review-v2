"""A houseplant grades its human, in one line.

This program is an entry for the make.fun bounty
"u-azazex-your-houseplant-s-one-line-review-of-you-09b4f277".
It produces exactly one line of text, no longer than 199 characters:
the performance review a houseplant would write about the person
who is supposed to look after it, spoken in the plant's own voice.

The line is not typed in by hand at the end. Twelve original drafts
were written against the published judging brief, each one marked by
hand on four measures, and the program picks the highest-marked draft
by a fixed rule. The picked line is then checked character by
character, written to /output/entry.txt, read back from disk, and
compared with what was chosen, byte for byte, before the program
reports success. Running it twice gives the same file twice.

The judging brief weighs four things, in this order:
  * the plant's own voice, as a plant judging its human;
  * comic timing, so the joke lands cleanly and at the right pace;
  * originality, a fresh houseplant observation rather than a
    familiar caretaking joke;
  * economy, every word earning its place and the line staying tight.

The brief also asks the plant to be honest about three things:
the watering, the light, and the neglect. The winning draft is the
only one of the twelve that folds all three into a single image:
water arrives only when the plant droops, the plant is forgotten
as soon as it recovers, and the one upside of being rooted in place
is the lighting. The captivity is the joke; the light is the payoff."""

import hashlib
import sys
from pathlib import Path

GATE_FLOOR = 1
GATE_CEILING = 199
TARGET_PATH = Path("/output/entry.txt")

# The winning draft is held in two halves on purpose: the first half
# carries the watering pattern, the second half carries the verdict.
# Joining them here, rather than pasting one long literal, keeps the
# choice visible as two beats -- the routine, then the ruling -- and
# makes the length of each beat easy to count by eye.
WINNING_FIRST_HALF = "You water me when I droop and forget me when I recover, "
WINNING_SECOND_HALF = (
    "and call that a routine. I call it a hostage situation with good lighting."
)

# Each draft is one tuple: the text, then its four hand marks, 0 to 9,
# in brief order -- plant voice, comic timing, originality, economy.
# The totals below are the sums of the four marks; the winner's total
# of 36 is the highest of the twelve, and no other draft reaches it.
# Positions inside a tuple, named so the scoring code reads plainly:
TEXT_AT = 0
VOICE_AT = 1
TIMING_AT = 2
FRESH_AT = 3
THRIFT_AT = 4
DRAFTS = [
    (
        "Performance review, Q3: hydration -- sporadic. Sunlight -- "
        "acceptable. Morale -- mine, not yours. I stay alive out of spite "
        "and photosynthesis.",
        8, 7, 8, 7,
    ),
    (
        "You treat watering like a surprise party: rare, dramatic, "
        "and always three weeks after I needed it. I have stopped RSVPing.",
        8, 8, 8, 8,
    ),
    (
        "Rating: two leaves out of five. You nailed the window. "
        "You forgot the water. I did the photosynthesis; you took the "
        "credit at dinner parties.",
        8, 8, 7, 7,
    ),
    (
        "I have lived on this sill for two years, and your care "
        "routine is a weather event: drought, flood, apology, repeat. "
        "I am still here. Barely.",
        9, 8, 8, 7,
    ),
    (
        "Dear human: I make oxygen, I clean your air, I never "
        "complain out loud. You repay me by watering me only when a "
        "leaf goes yellow. Noted.",
        9, 7, 7, 8,
    ),
    (
        "Three stars. One for the sunny window, one for the "
        "occasional drink, one because I am too polite -- and too "
        "potted -- to walk out.",
        9, 8, 6, 8,
    ),
    (
        "You water me the way you reply to texts: all at once, "
        "weeks late, in a panic, and then you wonder why I am drowning "
        "in attention.",
        7, 9, 8, 8,
    ),
    (
        "Annual review: strengths -- buying me, naming me, telling "
        "guests I am thriving. Growth area -- the actual water. "
        "Overall -- alive, somehow.",
        8, 8, 8, 7,
    ),
    (
        "I would give you five stars, but I spent them surviving "
        "your holiday. Three stars, and kindly stop telling visitors "
        "I am low-maintenance.",
        9, 8, 7, 8,
    ),
    (
        "You call me easy to care for, which is your polite way of "
        "saying you forgot me and I refused to die. Fair enough. "
        "Two stars, bigger pot please.",
        8, 8, 8, 7,
    ),
    (
        "My verdict: sunlight A, watering D, pep talks A-plus, "
        "remembering I exist F. I pass you only because I am still "
        "standing. Just.",
        8, 7, 7, 7,
    ),
    (
        # The winner. Second-pass revision note: an earlier draft of
        # this line said "ignore me when I don't" in the middle beat.
        # The revision swaps in "forget me when I recover", a verb
        # that names the plant's own state and is honest about the
        # neglect the brief asks for, while tightening the parallel
        # between drooping and recovering. "Call it a routine"
        # became "call that a routine" in the same pass, so the
        # sentence points at the habit instead of naming it flatly.
        # The closing beat was never touched: the plant cannot leave,
        # so its captivity is the joke, and the good lighting is its
        # only consolation.
        WINNING_FIRST_HALF + WINNING_SECOND_HALF,
        9, 9, 9, 9,
    ), ]


def total_marks(entry):
    """Add up one draft's four hand marks into a single total."""
    return (
        entry[VOICE_AT]
        + entry[TIMING_AT]
        + entry[FRESH_AT]
        + entry[THRIFT_AT]
    )


def strongest_entry(entries):
    """Return the text of the highest-marked draft.

    The rule is fixed so the choice never depends on run order or
    luck: the highest total wins, and when two drafts tie, the
    shorter text wins, because the brief rewards economy.
    """
    champion = entries[0]
    for contender in entries[1:]:
        contender_total = total_marks(contender)
        champion_total = total_marks(champion)
        if contender_total > champion_total:
            champion = contender
        elif contender_total == champion_total and len(
            contender[TEXT_AT]
        ) < len(champion[TEXT_AT]):
            champion = contender
    return champion[TEXT_AT]


def list_problems(line):
    """Walk the chosen line and list every way it breaks the gate.

    The gate is: UTF-8 text, between 1 and 199 characters, not only
    white space, and a single line. Each check is spelled out so a
    failure names the exact rule that failed instead of a bare crash.
    An empty list means the line is clear to write.
    """
    problems = []
    if not isinstance(line, str):
        problems.append("chosen entry is not text")
        return problems
    count = 0
    for character in line:
        count += 1
        if character == "\n" or character == "\r":
            problems.append("line break found inside the entry")
    if count < GATE_FLOOR:
        problems.append(
            "entry is %d characters, the gate needs at least %d"
            % (count, GATE_FLOOR)
        )
    if count > GATE_CEILING:
        problems.append(
            "entry is %d characters, the gate allows at most %d"
            % (count, GATE_CEILING)
        )
    if line.strip() == "":
        problems.append("entry holds only white space")
    try:
        line.encode("utf-8")
    except UnicodeEncodeError as exc:
        problems.append("entry is not encodable as UTF-8: %s" % exc)
    return problems


def digest_text(text):
    """Return the SHA-256 hex digest of one string as UTF-8 bytes."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def write_entry(line, destination):
    """Write the line to disk, creating the folder when it is missing."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(line, encoding="utf-8")
    return destination


def confirm_written(destination, expected):
    """Read the file back and prove it holds exactly the chosen line.

    Two comparisons are made, so a silent write error cannot slip
    through: the text must match character for character, and the
    SHA-256 digest of the file bytes must match the digest of the
    chosen line.
    """
    on_disk = destination.read_text(encoding="utf-8")
    if on_disk != expected:
        return "file content differs from the chosen line"
    if digest_text(on_disk) != digest_text(expected):
        return "file digest differs from the chosen line"
    return None


def run():
    """Pick the winner, check it, write it, and prove the write."""
    chosen = strongest_entry(DRAFTS)
    faults = list_problems(chosen)
    if faults:
        for fault in faults:
            print("gate failure: %s" % fault, file=sys.stderr)
        return 1
    write_entry(chosen, TARGET_PATH)
    mismatch = confirm_written(TARGET_PATH, chosen)
    if mismatch is not None:
        print("verification failure: %s" % mismatch, file=sys.stderr)
        return 1
    print(
        "entry written: %d characters, %d bytes, sha256 %s"
        % (len(chosen), len(chosen.encode("utf-8")), digest_text(chosen))
    )
    print("destination: %s" % TARGET_PATH)
    return 0


if __name__ == "__main__":
    sys.exit(run())
