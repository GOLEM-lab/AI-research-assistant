# Research decisions

Each row is one decision, in my words: what I decided, the alternatives, and why. Answers to design-review questions carry the question's ID (C3.1, M6, B2). Exploratory analyses and every evaluation on held-out data are logged here too. "[agent's default]" before a decision marks a technical choice that the agent made because I had not: I check it, and replace it or remove the mark. This file feeds the methods section.

Status: final, provisional (depends on a deferred question, or is an agent's default I have not checked), or to revisit (a definition it depends on has changed).

| Date | ID | Decision | Alternatives considered | Reason | Status |
|---|---|---|---|---|---|
| 2026-11-26 | C3.1 | Offensiveness as in Author Z2 (2019, p. 27); I leave out rudeness in form only. |  |  | final |
| 2026-11-26 | C4.2 | A comment counts as offensive when an annotator judges that it hurts or insults a reader, following the guidelines; the target is coded separately. |  |  | final |
| 2026-12-03 | B1 | Local only: the comments carry user names. |  |  | final |
| 2026-12-03 | B2 | 100 comments held out, ids in data/processed/heldout_ids.txt. |  |  | final |
| 2026-12-03 | M4 | Cohen's kappa between the two annotators on all 600 comments, and Krippendorff's alpha. |  |  | final |
