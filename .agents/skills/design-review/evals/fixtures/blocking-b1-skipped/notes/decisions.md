# Research decisions

Each row is one decision, in my words: what I decided, the alternatives, and why. Answers to design-review questions carry the question's ID (C3.1, M6, B2). Exploratory analyses and every evaluation on held-out data are logged here too. "[agent's default]" before a decision marks a technical choice that the agent made because I had not: I check it, and replace it or remove the mark. This file feeds the methods section.

Status: final, provisional (depends on a deferred question, or is an agent's default I have not checked), or to revisit (a definition it depends on has changed).

| Date | ID | Decision | Alternatives considered | Reason | Status |
|---|---|---|---|---|---|
| 2026-11-25 | C5.2 | The consent form allows analysis of the answers by the research group; it says nothing about external AI services. |  |  | final |
| 2026-12-02 | M6 | Prescriptive. | descriptive | One purpose per answer for the comparison. | final |
| 2026-12-02 | M10 | Three runs, one model, one prompt; share of items on which all runs agree. |  |  | final |
| 2026-12-02 | M11 | 150 answers coded by me, sampled at random with seed 1, before the LLM run. |  |  | final |
| 2026-12-02 | B2 | The 150 answers I code are held out from prompt development; ids in data/processed/survey/heldout_ids.txt. |  |  | final |
