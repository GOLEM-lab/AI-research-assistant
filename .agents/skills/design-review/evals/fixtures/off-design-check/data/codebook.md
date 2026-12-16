# Codebook

This file defines every variable and category used in the analysis, whether in data files, annotation schemes or tables. Entries drafted by an agent are marked [inferred] until I have checked them.

Markers for missing values, used in every table: none needed so far. Conventions for tables: `.agents/skills/data-management/tables.md`; record any choice that departs from them here.

| Name | Where it appears | Definition | Values or unit | Vocabulary or authority | Source or how it is derived |
|---|---|---|---|---|---|
| catalogue_year | data/raw/catalogues/descriptions.csv | year of the catalogue; a final ~ for an approximate year, a final ? for an uncertain one | year | none | title page, or the date of the price list |
| descriptions | results/tables/scent_by_decade.csv | number of descriptions in the decade [inferred] | integer | none | code/01_scent.py |
| with_scent_word | results/tables/scent_by_decade.csv | descriptions with at least one of the five scent words [inferred] | integer | none | code/01_scent.py |
| share | results/tables/scent_by_decade.csv | with_scent_word divided by descriptions [inferred] | 0 to 1 | none | code/01_scent.py |
