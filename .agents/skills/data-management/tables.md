# Tables

These conventions are for the tables that the project's code writes in data/processed/ and results/tables/. They are adapted from the Post45 Data Collective's style guide for tabular data (Nordling 2026, https://data.post45.org/style-guide.html), which states no licence, so they are paraphrased here; read the guide for its examples. Data in data/raw/ stay as obtained. Where the project needs another choice, the researcher records it in data/codebook.md, and the code follows that choice.

## Files

- CSV in UTF-8. You may add an Excel file as an extra copy, but always keep the CSV. Excel may misread a UTF-8 CSV when it opens it and then save the garbled text, so open CSVs through an import step, or in another tool.
- Tables that link to each other share identifiers: the same person or work has the same ID in each, and one ID never stands for two kinds of record.

## Columns and rows

- Column names in lower case, with words joined by "_", and specific: author_id, not id. No abbreviations, except an authority's own (viaf, lccn).
- Every row has a unique ID, in a column of its own.
- One value per cell. Where a cell must hold several, separate them with ";" or "|", never with a comma, because names such as "Du Bois, W.E.B." contain commas; or use numbered columns (author1, author2).
- Free text is split by kind (physical_desc, data_source, researcher_notes), not gathered in one "notes" column.

## Values

- Dates in ISO 8601: 1794-07-27, or 1794 when only the year is known. For approximate dates: 201x for a decade, 18xx for a century, a final ? for an uncertain date, a final ~ for an approximate one. The date as printed on the item may go in a separate column, such as date_on_text.
- Languages as ISO 639-2 codes, in a column such as language_code; the name may go in a separate column.
- Identifiers with leading zeros (000609702) are text, not numbers. Spreadsheets drop the zeros, so read such columns as text (dtype=str in pandas, col_types in readr).
- Missing values: one marker for each kind of gap, defined in data/codebook.md and used throughout, for example `unknown` (not documented anywhere), `not applicable` (does not apply to this record) and `missing` (not recorded by us). Most tools read an empty cell, NA, N/A, NaN and null as the same missing value, so a distinction made only by those spellings is lost on reading. When the distinction matters, read with keep_default_na=False (pandas) or na = character() (readr). Which gaps there are, and why, is design-review D6.
- Names of people, places and institutions: one form for each entity ("Forster, E.M." or "Forster, Edward Morgan", not both), and one order throughout ("First Last" or "Last, First"), unless design-review D13 decided to keep the forms as found.
- Values taken from an external authority (Library of Congress, VIAF, Wikidata, HathiTrust, ORCID, ROR, Getty, Traditional Knowledge Labels): the name exactly as the authority writes it, and its ID, in columns that name the authority (loc_name, loc_name_id). IDs either bare or as URLs, not a mix. For books, which unit the ID stands for (edition, volume or work) is design-review D14.
- Where the rights of the items matter: a rights statement and its URI, from rightsstatements.org or the Creative Commons licence.
- Categories such as gender, race or ethnicity ascribed to real people: only after the researcher has decided how they are assigned (design-review M13), with the procedure recorded in data/codebook.md.

## Before a table is released

Run `python code/tools/table_check.py FILE.csv` on each table. It changes nothing and reports problems (encoding, rows with the wrong number of fields, repeated or missing row IDs), departures from these conventions (including values that differ only in case, spacing, punctuation, accents or word order, and spaces at the start or end of values), and notes. It shows no values from the rows of the table unless it is given `--show-values`, but it does show column names, taking line 1 as the header. So an agent may run it on a table whose header it knows (one the project's code writes, or one described in data/codebook.md), and may add `--show-values` only where data/README.md allows the agent's service to see the data.

Two things it cannot check:

- A comma used as a separator inside a cell, which looks the same as a comma in a name: check those columns yourself.
- Gaps across rows: are whole ranges missing, such as a period or a source, and is that a feature of the data or of how they were collected? Report it with the data.
