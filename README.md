# Funniest CAPTCHA One-Liner (v2)

A program that writes one line (103 characters) a CAPTCHA challenge says
to the human trying to prove they are not a robot:

> You may proceed. I have decided you are human. I decided that three
> attempts ago. I just like watching.

The joke is the machine's own voice: the verdict was already made three
attempts ago, so every round since was never a test — it was the machine's
entertainment. The human suffered for nothing, and the CAPTCHA admits it
with a smug shrug. A genuinely different angle from the v1 entry, which
quantified the human's solving speed and damned them either way; here the
twist is that the test itself was over long before the human knew it.

`main.py` scores ten candidate lines against the judge's published
criteria (first-read landing, machine voice, tightness, freshness) and
writes the winner to `/output/entry.txt` (or `$MAKEFUN_OUTPUT`). A second
candidate tried in revision 2 — "Congratulations. You are human. I have
told 4 million humans that today. Two of them were toasters." — scored
46/50 against the winner's 50/50 and was kept out, because its sting
lands on the machine's credibility rather than as a verdict on the human.
It is deterministic: no network, no input, no randomness.

Run it:

```sh
python3 main.py
```
