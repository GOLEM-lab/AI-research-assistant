# Codebook

This file defines every variable and category used in the analysis, whether in data files, annotation schemes or tables. Entries drafted by an agent are marked [inferred] until I have checked them.

Markers for missing values, used in every table: none needed so far. Conventions for tables: `.agents/skills/data-management/tables.md`; record any choice that departs from them here.

| Name | Where it appears | Definition | Values or unit | Vocabulary or authority | Source or how it is derived |
|---|---|---|---|---|---|
| kind | data/raw/notices/notices.csv | what the notice is about: a sailing that is late, or one that does not run | delay, cancellation | none | read from the text by the author |
| period | results/tables/apologies_by_period.csv | the two years before the charter of 1 January 2017, or the two years after it | 2015-2016, 2017-2018 | none | code/01_apologies.py, from the date |
| notices | results/tables/apologies_by_period.csv | number of notices in the period | integer | none | code/01_apologies.py |
| with_apology | results/tables/apologies_by_period.csv | notices with at least one of the four words for an apology (see Indicators in AGENTS.md) | integer | none | code/01_apologies.py |
| share | results/tables/apologies_by_period.csv | with_apology divided by notices | 0 to 1 | none | code/01_apologies.py |
