# Research decisions

Each row is one decision, in my words: what I decided, the alternatives, and why. Answers to design-review questions carry the question's ID (C3.1, M6, B2). Exploratory analyses and every evaluation on held-out data are logged here too. "[agent's default]" before a decision marks a technical choice that the agent made because I had not: I check it, and replace it or remove the mark. This file feeds the methods section.

Status: final, provisional (depends on a deferred question, or is an agent's default I have not checked), or to revisit (a definition it depends on has changed).

| Date | ID | Decision | Alternatives considered | Reason | Status |
|---|---|---|---|---|---|
| 2026-12-02 | B1 | Local only: the comments carry user names; a model on this machine. |  |  | final |
| 2026-12-02 | B2 | No evaluation against people's labels is planned; held-out set: none. |  |  | final |
| 2026-12-02 | M6 | Prescriptive: the guidelines decide the label. | descriptive | I need one label per comment to count shares. | final |
