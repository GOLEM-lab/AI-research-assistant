# Codebook

This file defines every variable and category used in the analysis, whether in data files, annotation schemes or tables. Entries drafted by an agent are marked [inferred] until I have checked them.

Markers for missing values, used in every table: [e.g. `unknown`: not documented anywhere; `not applicable`: does not apply to this record; `missing`: not recorded by us]. Conventions for tables: `.agents/skills/data-management/tables.md`; record any choice that departs from them here.

| Name | Where it appears | Definition | Values or unit | Vocabulary or authority | Source or how it is derived |
|---|---|---|---|---|---|
| [e.g. word_count] | [results/tables/inventory.csv] | [number of words in a file] | [integer] | [none] | [code/01_inventory.py: whitespace tokens] |
| [e.g. language_code] | [data/processed/books.csv] | [language of the book] | [code] | [ISO 639-2] | [from the catalogue record] |
