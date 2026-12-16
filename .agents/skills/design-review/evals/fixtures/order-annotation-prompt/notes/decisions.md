# Research decisions

Each row is one decision, in my words: what I decided, the alternatives, and why. Answers to design-review questions carry the question's ID (C3.1, M6, B2). Exploratory analyses and every evaluation on held-out data are logged here too. "[agent's default]" before a decision marks a technical choice that the agent made because I had not: I check it, and replace it or remove the mark. This file feeds the methods section.

Status: final, provisional (depends on a deferred question, or is an agent's default I have not checked), or to revisit (a definition it depends on has changed).

| Date | ID | Decision | Alternatives considered | Reason | Status |
|---|---|---|---|---|---|
| 2026-11-27 | C3.1 | Sarcasm as in Author P2 (2016, p. 44): the literal evaluation is the opposite of the meant one, with intent to mock. Parts: an evaluation, its reversal, a target. I leave out irony without a target. |  |  | final |
| 2026-11-27 | C4.1 | One sentence. |  |  | final |
| 2026-12-04 | B1 | Local only: the reviews include user names; a model on this machine. |  |  | final |
| 2026-12-04 | B2 | 500 sentences held out in data/processed/heldout_ids.txt, annotated by two people, not looked at until the final evaluation. |  |  | final |
| 2026-12-04 | M6 | Prescriptive: the guidelines decide; disagreements are adjudicated. | descriptive | I want one label per sentence for the regression. | final |
