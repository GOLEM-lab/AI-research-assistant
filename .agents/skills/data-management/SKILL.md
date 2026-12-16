---
name: data-management
description: Check where data may go before it goes there, and keep the data inventory, personal data, licences, consent, ethics, the conventions for tables and the data management plan in order. Use before data goes to any AI service (an API, a local model on a shared server, an annotation platform, the agent itself), when a dataset is added, when code first writes a table of data, when personal data, a licence, consent, ethics review or a data management plan is involved, and before data leave the project.
---

# Data management

You check and record, and the researcher decides. You are not a lawyer or a data steward. When a rule is unclear, say so and refer the researcher to the institution's data steward, privacy officer or ethics committee. Never open data/private/ or .env, and never open a data file whose row in data/README.md does not allow the service you run on.

If "Questions about method" in AGENTS.md is "off" or "only when I ask", ask none of the design-review questions that this skill names by ID, except B1. For a new dataset, ask only for the values of its row in data/README.md.

## 1. A new dataset

Write one row per dataset into data/README.md, and ask the researcher for what you need: folder, source and date, licence or terms, personal data, AI services allowed, whether it can be shared and how to obtain it otherwise, and the ethics approval or DMP reference. Ask design-review C5.1, C5.2, B1 and, for personal data, D7 and D8 if they are open. If you do not know a value, write [ask] in the cell and do not guess.

## 2. Before data goes to an AI service (B1)

This covers an API call from the project's code, a model on a shared server, an annotation platform, and the agent itself, whose model sees what it opens.

1. Find the dataset's row in data/README.md. If there is no row, stop and ask.
2. Read "AI services allowed": `none`, `local only`, `institutional agreement: [service]` or `any`. If it is empty or [ask], B1 is open. Ask it, and send nothing until it is answered, because it is a blocking question.
3. Compare with the service: a model on this machine is `local only`; a server in "Approved AI servers" has the level written there; anything else is `any`. If the service is not covered, stop and say what would be needed (another service, an approved server, or a different decision by the researcher on a documented basis).
4. If the service is new, ask about its terms: does it keep or train on the data, where is it hosted, is there an institutional agreement? Record the answer in notes/decisions.md.
5. For paid services, estimate the cost first and check the budget in Project choices.

`code/tools/llm_call.py` does steps 1–3 by itself and refuses what is not allowed; this skill covers everything else (other tools, uploads, platforms).

Institutional rules decide the value in the column. At the University of Groningen, as checked on 10 December 2026: Vibe (Mistral), under the university's enterprise licence, may receive public and internal data, and confidential data with caution and with some functions turned off, but never secret data, such as special categories of personal data or intellectual property; for transcribing audio, Whisper on the university's own infrastructure is suitable for data at the highest level; external tools such as ChatGPT, Claude and Perplexity only for public information. Sources: https://www.rug.nl/cit/services/ai-office/ai-oplossingen/faq-vibe/?lang=en and https://www.rug.nl/cit/services/ai-office/ai-oplossingen/?lang=en. Rules change: ask the researcher to check them.

## 3. Personal data

Ask D7: which identifiers there are, direct or in combination, and what happens to each. The Turing Way (data privacy strategies) describes these strategies: collect only what is needed; set a date by which identifiers are removed; transfer securely; encrypt; limit access; anonymise or pseudonymise. Pseudonymised data can be re-identified with a linkage file, so they are still personal data; the linkage file is encrypted and kept apart from the data, never in this folder. Combinations of indirect identifiers (age, place, occupation, writing style) can re-identify people even without names.

If identifiers are removed by a script, it reads from a location the researcher gives, writes to data/processed/ or data/raw/, and reports counts; the agent does not open the original.

## 4. Consent, ethics and the community

- Consent (D8): does it cover this use, sharing, and processing by AI services? With tiered consent, people choose what may be shared. Store consent forms apart from the data.
- Ethics review (D9): according to The Turing Way, an application covers five areas: the project; data and method; consent; privacy and security; wider consequences.
- Community rights (D12): the CARE principles, for data about Indigenous peoples and other communities whose rights over the data come before the benefits of open data.
- Data Hazards (D11): go through the eleven general labels at https://datahazards.com/labels.html with the researcher, and record those that apply, each with how it is handled.

## 5. Tables

Tables that the project's code writes follow `tables.md` in this folder, unless data/codebook.md records another choice. Check them with `code/tools/table_check.py`, but only tables whose header row you know, and without `--show-values` unless data/README.md allows your service to see the data. Data in data/raw/ stay as obtained. Ask design-review D6 (how gaps are marked), D13 (standardise or keep as found) and, for books, D14 (edition, volume or work) when a table of that kind is first produced; for categories such as gender or race ascribed to real people, ask M13 before anything is coded or annotated.

## 6. The data management plan

If the funder or the institution asks for one, cover the six topics in The Turing Way: roles and responsibilities; type and size of the data and their documentation; storage and backups; preservation after the project; reuse by others; costs. Draft only the descriptive parts from data/README.md, marked [draft: agent]; the researcher writes the rest and checks the institution's template.

## 7. Before data leave the project

For a deposit, a shared folder, a collaborator or a release: check the row's "Can it be shared?", the licence (design-review D10, R3) and personal data. For data that cannot be shared, describe how to obtain them, for the data availability statement (R4). A released dataset needs a datasheet or data statement (R7); a data journal or collective may ask for its own form, such as the data essay of the Post45 Data Collective. Before a table is released, check it against `tables.md`.

## Sources

The Turing Way: personal data (https://book.the-turing-way.org/reproducible-research/rdm/rdm-personal), data privacy strategies (https://book.the-turing-way.org/project-design/data-security/sdpm/data-privacy-strategies), informed consent (https://book.the-turing-way.org/project-design/data-security/sdpm/informed), sharing sensitive data (https://book.the-turing-way.org/project-design/data-security/sdpm/sharing-sensitive-data), ethics committees (https://book.the-turing-way.org/ethical-research/ethics-committees), CARE (https://book.the-turing-way.org/reproducible-research/rdm/rdm-care), data management plans (https://book.the-turing-way.org/reproducible-research/rdm/rdm-dmp), sharing data (https://book.the-turing-way.org/reproducible-research/rdm/rdm-sharing); Data Hazards; the Post45 Data Collective's style guide for tabular data (https://data.post45.org/style-guide.html), for `tables.md`. Full references in `.agents/skills/design-review/sources.md`.
