# Research decisions

Each row is one decision, in my words: what I decided, the alternatives, and why. Answers to design-review questions carry the question's ID (C3.1, M6, B2). Exploratory analyses and every evaluation on held-out data are logged here too. "[agent's default]" before a decision marks a technical choice that the agent made because I had not: I check it, and replace it or remove the mark. This file feeds the methods section.

Status: final, provisional (depends on a deferred question, or is an agent's default I have not checked), or to revisit (a definition it depends on has changed).

| Date | ID | Decision | Alternatives considered | Reason | Status |
|---|---|---|---|---|---|
| 2026-09-14 | C2.2 | Compare: two periods of the same kind of book. | describe one period |  | final |
| 2026-09-16 | C3.1 | Assumed knowledge as in Author Q (2012, p. 17): what a recipe leaves out because the reader is expected to know it. |  |  | final |
| 2026-09-16 | C4.2 | Count the words in the instructions of a recipe, without the title and the list of ingredients. | count the steps | many recipes are one paragraph, without numbered steps | final |
| 2026-09-18 | C5.4 | 1950–1969 against 1970–1989. | four decades | some decades have fewer than ten books | final |
| 2026-09-28 | B1 | Any AI service: the archive allows research use and sharing, and the names of the contributors are removed. |  |  | final |
| 2026-11-06 | P4 | Mean per cookbook first, then per period; bootstrap over cookbooks. | all recipes together | recipes in one book are alike | final |
| 2026-12-07 | R3 | Table and word counts under CC BY 4.0. |  |  | final |
