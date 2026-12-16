# Tests of the template's own tools

These tests check the tools that come with the template, not your research code:

- `test_llm_call.py`: `code/tools/llm_call.py`, the permission check against data/README.md, label extraction, retries, and complete runs against a mock server on 127.0.0.1, including the judge workflow of annotation-design (a blind file from `agreement.py sample`, judged with the template's `judge-prompt.txt`);
- `test_agreement.py`: `code/tools/agreement.py`, Cohen's kappa and Krippendorff's alpha on worked examples, and every subcommand;
- `test_table_check.py`: `code/tools/table_check.py`, on small invented tables: encoding, structure, row IDs, the conventions of tables.md, and that no value from a table is printed without `--show-values`;
- `test_setup_project.py`: `setup_project.py`, run on copies in temporary folders, including the copy of the skills to `.claude/skills/` (without the `evals/` folders) and the option `--no-method-questions`;
- `test_release_check.py`: `.agents/skills/release-check/scripts/release_check.py`, on projects set up in temporary folders;
- `test_evals.py`: the structure of the design-review evaluations in `.agents/skills/design-review/evals/` and their `prepare.py`, and that design-check, paper-review and their scenarios name the levels of each skill in the same way;
- `test_questions_off.py`: the setting "Questions about method": every skill that tells the agent to ask a question from the bank says what happens when the setting is "off" or "only when I ask", and the section of AGENTS.md that the skills refer to exists;
- `test_question_bank.py`: the question bank, `.agents/skills/design-review/questions.md`: every entry has its fields (Ask, Explain, Enough when, If left open, Source) in that order, every ID in a "Depends on" line or in the text of a question exists, no question waits for itself, directly or in a cycle, and the number of questions is the one stated in the bank, in SETUP.md and in .github/README.md.

`helpers.py` holds what the tests share; it is not a test module.

## Running them

From the project root:

```
python3 -m unittest discover -s tests -v
```

(On Windows, `py -m unittest discover -s tests -v`.) The tests use only the Python standard library, usually take one or two minutes, and need no network, because the only server they contact is one that they start themselves on 127.0.0.1. They do not use a real API key. Projects are created in temporary folders (under /tmp, or in the system's own temporary folder if there is no /tmp) and removed at the end, because `setup_project.py` refuses cloud-synced folders such as Google Drive or Dropbox; one test checks that refusal on the template's own folder when it sits in such a folder, and changes nothing there. Creating a project makes a Python environment (`.venv`), which takes a few seconds.

A test marked "expected failure" documents a known bug in the template; at the moment there are none. The comment above such a test names the file, the line and what goes wrong. When the bug is fixed, the test starts to "unexpectedly succeed"; then remove the `@unittest.expectedFailure` line.

## In your project

These files came with the template. You may delete the folder, or keep it and add tests for your own code next to them (files named `test_*.py`). If you change one of the template's tools, run the tests again. The tests that compare with the template's own AGENTS.md and TASKS.md are skipped in a project.
