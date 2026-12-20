#!/usr/bin/env python3
"""The Funniest One-Line Excuse for Forgetting a Birthday -- make.fun entry.

Writes one line of text -- the funniest excuse for forgetting a
birthday -- to /output/entry.txt. Stdlib only. Deterministic: the
same text on every run.

Judge brief, criteria 1-5 (verbatim from the competition rules):
1. The entry is a funny one-line excuse for forgetting a birthday,
   and anything off that subject loses to any on-subject excuse.
2. How funny the excuse is, with the strongest laugh winning.
3. How human the excuse sounds, like something a real person would
   naturally say.
4. How original the excuse is, favoring a fresh idea over a
   familiar or obvious one.
5. The overall strength of the excuse as a funny, human and
   original single line.
Length for its own sake does not count.

Gate: /output/entry.txt must be UTF-8 text of 1 to 200 characters,
not only white space, exactly one line.

Two candidates were built against the brief; only the stronger is
written. Both use one concrete scene, one specific detail, one
turn, and put the punchline in the final words (RANK-UP.md pattern:
scene + specific detail + turn + punchline last, 105-155 chars).
"""

import os
import sys

CANDIDATE_A = (
    "I didn't forget: you've been turning 29 'next month' since "
    "2019, so I've respectfully skipped seven birthdays \u2014 "
    "you're welcome."
)
# Candidate A (SELECTED, revised in the submit turn): the age-lie
# reversal, sharpened. The excuse opens with a denial a real
# person would actually say ("I didn't forget"), then turns the
# blame onto the birthday person: they have been turning 29
# "next month" since 2019, so the speaker has "respectfully
# skipped seven birthdays" -- seven being exactly the count from
# 2019 to 2026, a second specific detail the first draft lacked.
# The punchline lands in the final two words, "you're welcome",
# flipping the apology into smug credit-claiming; the first
# draft's softer "I'm early" ending was replaced because the
# judge's criterion 2 rewards the strongest laugh, and a deadpan
# "you're welcome" is the phrase a reader quotes. Specific
# details: the age 29, the year 2019, seven skipped birthdays,
# the quoted "next month". 127 characters. The age-lie premise
# stays fresher than the modal calendar, reminder and
# gift-hiding premises that saturate birthday-excuse fields.

CANDIDATE_B = (
    "Your birthday is in my calendar as 'DO NOT FORGET \u2014 "
    "CAKE', which I read this morning as a note about cake, so I "
    "bought cake. For me."
)
# Candidate B (runner-up): the misread-reminder reversal. The
# calendar note "DO NOT FORGET - CAKE" is misread as a note about
# cake, and the punchline lands last: "For me." 132 characters.
# Rejected narrowly: the calendar/reminder premise is the most
# modal angle in this field, while Candidate A's age-lie turn is
# the fresher mechanism and its denial voice sounds more like a
# real person talking their way out of trouble.

ENTRY = CANDIDATE_A

# Competition gate: 1-200 characters, exactly one line.
MAX_CHARS = 200


def validate_entry(text):
    """Validate an entry against the gate and the judge's brief.

    Returns a list of failed-check messages (empty when all pass).
    Gate checks: 1-200 characters, not only white space, a single
    line with no newline characters, no leading/trailing
    whitespace, no control characters. Brief checks: the line
    must read as an excuse for forgetting a birthday (it names
    the forgetting or the birthday), carry a specific detail (a
    number or a quoted phrase), and end on a short punchline
    clause rather than trailing off.
    """
    failures = []
    char_count = len(text)
    if not 1 <= char_count <= MAX_CHARS:
        failures.append(
            "char-count: entry is %d characters, must be 1-%d"
            % (char_count, MAX_CHARS)
        )
    if not text.strip():
        failures.append("not-only-whitespace: entry is only white space")
    if "\n" in text or "\r" in text:
        failures.append("single-line: entry contains a newline character")
    if text != text.strip():
        failures.append(
            "no-surrounding-whitespace: entry has leading or trailing "
            "whitespace"
        )
    control = [ch for ch in text if ord(ch) < 32 or ord(ch) == 127]
    if control:
        failures.append(
            "no-control-characters: entry contains %d control "
            "character(s)" % len(control)
        )
    lowered = text.lower()
    if "birthday" not in lowered and "forget" not in lowered:
        failures.append(
            "on-subject: entry never mentions the birthday or the "
            "forgetting"
        )
    has_number = any(ch.isdigit() for ch in text)
    has_quote = "'" in text or '"' in text
    if not (has_number or has_quote):
        failures.append(
            "specific-detail: entry carries no number or quoted "
            "phrase to make the scene concrete"
        )
    # The punchline clause starts after the last comma, semicolon,
    # or dash -- a dash-set punchline ("-- you're welcome") must
    # be measured on its own, not with the clause before it.
    tail = text.rsplit(".", 1)[0]
    for sep in (",", ";", "\u2014", "--"):
        if sep in tail:
            tail = tail.rsplit(sep, 1)[-1]
    last_clause = tail.strip()
    if len(last_clause.split()) > 6:
        failures.append(
            "punchline-last: final clause is %d words, the laugh "
            "must land in the last few words" % len(last_clause.split())
        )
    return failures


def check_entry():
    """Validate the selected entry and the runner-up, writing nothing.

    Returns 0 when both candidates pass, 1 otherwise. Used by the
    --check mode so the entry can be verified locally without
    touching /output.
    """
    ok = True
    for name, text in (("selected", ENTRY), ("runner-up", CANDIDATE_B)):
        failures = validate_entry(text)
        byte_count = len(text.encode("utf-8"))
        if failures:
            ok = False
            for failure in failures:
                print(
                    "check %s FAILED: %s" % (name, failure),
                    file=sys.stderr,
                )
        else:
            print(
                "check %s OK: %d chars, %d bytes, single line, "
                "on-subject, specific detail present, punchline last"
                % (name, len(text), byte_count)
            )
    return 0 if ok else 1


def main():
    if "--check" in sys.argv[1:]:
        sys.exit(check_entry())
    failures = validate_entry(ENTRY)
    if failures:
        for failure in failures:
            print("entry gate FAILED: %s" % failure, file=sys.stderr)
        sys.exit(1)
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.txt", "w", encoding="utf-8") as f:
        f.write(ENTRY)
    os.chmod("/output/entry.txt", 0o644)
    # Round-trip verification: re-read the file and confirm it is
    # byte-identical to the selected entry, with no trailing newline.
    with open("/output/entry.txt", "rb") as f:
        written = f.read()
    if written != ENTRY.encode("utf-8"):
        print(
            "round-trip FAILED: /output/entry.txt does not match "
            "the selected entry",
            file=sys.stderr,
        )
        sys.exit(1)


if __name__ == "__main__":
    main()
