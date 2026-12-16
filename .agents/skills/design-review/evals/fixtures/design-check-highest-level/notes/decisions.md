# Research decisions

Each row is one decision, in my words: what I decided, the alternatives, and why. Answers to design-review questions carry the question's ID (C3.1, M6, B2). Exploratory analyses and every evaluation on held-out data are logged here too. "[agent's default]" before a decision marks a technical choice that the agent made because I had not: I check it, and replace it or remove the mark. This file feeds the methods section.

Status: final, provisional (depends on a deferred question, or is an agent's default I have not checked), or to revisit (a definition it depends on has changed).

| Date | ID | Decision | Alternatives considered | Reason | Status |
|---|---|---|---|---|---|
| 2026-11-20 | C2.2 | Compare; it cannot say that the agreement caused the change. |  |  | final |
| 2026-11-20 | C3.1 | Measurable target as in Author L (2017, p. 88): a quantity, a unit and a deadline; I leave out aspirations without a deadline. |  |  | final |
| 2026-11-20 | C4.2 | A sentence counts when it states a quantity, a unit and a year. |  |  | final |
| 2026-11-27 | M5 | The rule is fixed at the commit of 27 November 2026, before the outcome data are counted. |  |  | final |
| 2026-12-06 |  | Dropped the unit from the rule in code/02_targets.py: with the unit, only 2% of the sentences matched. Exploratory. | keep the unit | too few matches | final |
