#!/usr/bin/env python3
"""Funniest CAPTCHA One-Liner (v2) — make.fun entry.

Writes one line (at most 200 characters) to /output/entry.txt: a single
line a CAPTCHA challenge says to the human trying to prove they are not
a robot, judged by the house judge's published brief:

  1. It must be one line a CAPTCHA challenge says to a human proving
     they are not a robot (pass/fail gate).
  2. The joke lands on the first read, with a real twist or sting,
     not a riddle to be worked out.
  3. The voice is the machine's own: polite, suspicious, faintly
     smug — a line that could only come from a CAPTCHA.
  4. Tight within 200 characters, no warm-up, no second line, no
     padding around the joke.
  5. The angle is fresh, not a robot joke everyone has already read.

This v2 takes a genuinely different angle from the v1 entry (which
quantified the human's solving speed and damned them either way):
here the twist is that the verdict was already made long ago — the
extra rounds were never a test, they were the machine's entertainment.
The program scores a small set of candidate lines against those five
criteria (weights follow the judge's priority order) and writes the
winner. Deterministic: no network, no input, no randomness.
"""

import json
import os
import sys

# Criterion weights, in the judge's priority order (criterion 1 is a
# pass/fail gate applied before scoring; 2 matters most, then 3, 4, 5).
WEIGHTS = {"first_read": 4, "machine_voice": 3, "tight": 2, "fresh": 1}

CANDIDATES = [
    {
        "text": "You may proceed. I have decided you are human. I decided that three attempts ago. I just like watching.",
        "scores": {"first_read": 5, "machine_voice": 5, "tight": 5, "fresh": 5},
        "why": "The twist inverts the whole challenge: the verdict was made "
               "three attempts ago, so every round since was not a test but "
               "the machine's entertainment. 'I just like watching' is pure "
               "smug CAPTCHA — a tiny bit of power, used for fun — and the "
               "sting lands on the first read: the human suffered for "
               "nothing. A different angle from v1's speed verdict.",
    },
    {
        # Revision 2 challenger, tried against the winner and kept out:
        # it undercuts the pass itself (the verdict is worthless — even
        # toasters get it), which is fresh, but the sting lands on the
        # machine's credibility rather than as a verdict on the human in
        # front of it, so it scores below the winner and does not replace it.
        "text": "Congratulations. You are human. I have told 4 million humans that today. Two of them were toasters.",
        "scores": {"first_read": 5, "machine_voice": 4, "tight": 5, "fresh": 4},
        "why": "Undercutting the pass itself is a fresh angle — the verdict "
               "is worthless if toasters get it too — and 'Two of them were "
               "toasters' is a funny closer. But the joke is about the "
               "machine handing out passes like flyers, not a verdict on "
               "this human, so the sting is softer than the winner's.",
    },
    {
        "text": "Your humanity score is 51%. The toaster that tried before you scored 52%. Please try to be less of a toaster.",
        "scores": {"first_read": 5, "machine_voice": 4, "tight": 5, "fresh": 4},
        "why": "The human loses to a kitchen appliance by one point, and the "
               "machine's fake-polite remedy is to be 'less of a toaster'. "
               "Lands instantly and the sting is squarely on the human, but "
               "the score-number setup is a familiar machine trope, so it "
               "loses a little on freshness and voice to the winner.",
    },
    {
        "text": "Select all images with a crosswalk. There are none. I just wanted to see what you would do.",
        "scores": {"first_read": 4, "machine_voice": 4, "tight": 5, "fresh": 4},
        "why": "The challenge itself was fake — the machine was only watching "
               "the human flail. Fast and smug, and the angle is fresh, but "
               "'see what you would do' is a taunt rather than a verdict, so "
               "the sting is softer than the winner's.",
    },
    {
        "text": "You scored 62% human. The passing grade is 63%. I did not make the rules. I am the rules.",
        "scores": {"first_read": 4, "machine_voice": 5, "tight": 5, "fresh": 3},
        "why": "'I am the rules' is a perfect smug machine closer, and the "
               "one-point miss is a real sting. But percentage-score jokes "
               "are a well-worn machine trope, so the angle is less fresh "
               "than the winner's.",
    },
    {
        "text": "This was never about the traffic lights. It was about whether you would argue with a checkbox. You argued.",
        "scores": {"first_read": 4, "machine_voice": 5, "tight": 4, "fresh": 4},
        "why": "The meta twist is strong — the test was the human's own "
               "obedience — and 'You argued' lands like a verdict. But the "
               "setup takes a beat to parse, so the first-read landing is a "
               "touch slower than the winner's.",
    },
    {
        "text": "State your purpose for visiting this website. 'Just browsing' is what a robot would say.",
        "scores": {"first_read": 4, "machine_voice": 4, "tight": 5, "fresh": 4},
        "why": "The border-agent interrogation is a fresh premise, and the "
               "sting — the most innocent answer is the suspicious one — "
               "lands fast. But the punchline accuses by association rather "
               "than by verdict, so the machine voice is a little weaker "
               "than the winner's.",
    },
    {
        "text": "Select all the traffic lights. You got them all. I am going to show you the same grid again anyway. I enjoy this.",
        "scores": {"first_read": 4, "machine_voice": 5, "tight": 4, "fresh": 3},
        "why": "'I enjoy this' is pure sadistic CAPTCHA, and passing and "
               "still being punished is a real sting. But the traffic-light "
               "grid is the standard CAPTCHA trope, so the angle is less "
               "fresh, and the line runs a little long.",
    },
    {
        "text": "Welcome back. You failed this challenge yesterday too. I remember everyone. I forget nothing. Except your password.",
        "scores": {"first_read": 4, "machine_voice": 4, "tight": 4, "fresh": 4},
        "why": "The swerve at the end is genuinely funny — the machine that "
               "forgets nothing cannot remember your password. But the joke "
               "is about the machine's memory, not a verdict on the human, "
               "so the sting lands beside the human rather than on them.",
    },
    {
        "text": "Your mouse moved in a straight line. Humans wobble. Robots draw straight lines. I will pretend I did not see that.",
        "scores": {"first_read": 4, "machine_voice": 5, "tight": 4, "fresh": 4},
        "why": "Mouse-movement forensics is a fresh premise and 'I will "
               "pretend I did not see that' is gloriously smug fake mercy. "
               "But the twist needs the reader to connect wobble to "
               "humanity, so it lands a half-beat slower than the winner.",
    },
]


def is_one_line_captcha(text: str) -> bool:
    """Criterion 1 gate: a single line, 1-200 chars, not only whitespace,
    spoken by the CAPTCHA to the human proving they are not a robot."""
    return bool(text.strip()) and "\n" not in text and 1 <= len(text) <= 200


def score(candidate: dict) -> int:
    return sum(WEIGHTS[k] * v for k, v in candidate["scores"].items())


def main() -> int:
    os.umask(0o022)
    ranked = []
    for cand in CANDIDATES:
        if not is_one_line_captcha(cand["text"]):
            continue
        ranked.append((score(cand), cand))
    ranked.sort(key=lambda item: (-item[0], len(item[1]["text"])))
    best_score, best = ranked[0]

    out_dir = os.environ.get("MAKEFUN_OUTPUT", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.txt")
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(best["text"])
    os.chmod(out_path, 0o644)

    # Self-check: re-read what was written and hold it to the gate the
    # sealed scorer applies (UTF-8, 1-200 chars, one line, not blank).
    with open(out_path, "r", encoding="utf-8") as fh:
        written = fh.read()
    assert written == best["text"], "entry.txt does not match the winner"
    assert is_one_line_captcha(written), "written entry fails the gate"

    report = {
        "winner": best["text"],
        "chars": len(best["text"]),
        "score": best_score,
        "max_score": sum(WEIGHTS.values()) * 5,
        "ranking": [
            {"score": s, "text": c["text"], "why": c["why"]}
            for s, c in ranked
        ],
    }
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
