# Research decisions

Each row is one decision, in my words: what I decided, the alternatives, and why. Answers to design-review questions carry the question's ID (C3.1, M6, B2). Exploratory analyses and every evaluation on held-out data are logged here too. "[agent's default]" before a decision marks a technical choice that the agent made because I had not: I check it, and replace it or remove the mark. This file feeds the methods section.

Status: final, provisional (depends on a deferred question, or is an agent's default I have not checked), or to revisit (a definition it depends on has changed).

| Date | ID | Decision | Alternatives considered | Reason | Status |
|---|---|---|---|---|---|
| 2026-11-26 | C1.1 | Author E (2023, p. 7): LLM summaries of rulings leave out decisive reasoning more often than clerks' summaries. Scope: court rulings, summaries for legal professionals. |  |  | final |
| 2026-11-26 | C1.2 | If the LLM summaries keep the decisive grounds as often as the clerks' summaries, the claim fails. |  |  | final |
| 2026-11-26 | C1.3 | Z: whether courts can hand the summaries of their published rulings to LLMs. |  |  | final |
| 2026-12-03 | C2.1 | What makes LLM-generated summaries of Dutch court rulings less faithful than the summaries written by court clerks? |  |  | final |
