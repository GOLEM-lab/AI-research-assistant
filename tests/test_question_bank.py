"""Checks of the design-review question bank, .agents/skills/design-review/questions.md: the
fields of every entry, the number of questions, the IDs and the "Depends on" lines. design-review
never asks a question before those it depends on have an answer, so a wrong ID or a cycle would hold
questions back for ever."""

from __future__ import annotations

import re
import unittest

import helpers

BANK = helpers.ROOT / ".agents" / "skills" / "design-review" / "questions.md"
ID = re.compile(r"[A-Z]\d+(\.\d+)?")
ENTRY = re.compile(r"(?m)^#### ")
# The field ends at the next " · " (Blocking, Cannot be undone later) or at the end of the line.
DEPENDS_ON = re.compile(r"Depends on: *([^·\n]*)")
FIELDS = ["Ask", "Explain", "Enough when", "If left open", "Source"]
FIELD_LINE = re.compile(rf"(?m)^({'|'.join(FIELDS)}):(.*)$")
# The files that state the number of questions, with the words around it.
COUNT_STATED = {BANK: r"holds\s+(\d+)\s+questions",
                helpers.ROOT / "SETUP.md": r"bank\s+of\s+(\d+)",
                helpers.ROOT / ".github" / "README.md": r"bank\s+of\s+(\d+)"}


def entries(text: str) -> list:
    """(ID, the "Depends on" fields of its entry) for every question, in the order of the bank."""
    return [(entry.split(None, 1)[0], [field.strip() for field in DEPENDS_ON.findall(entry)])
            for entry in ENTRY.split(text)[1:]]


def field_lines(text: str) -> list:
    """(ID, the (field, content) pairs of its entry, from Ask to Source) for every question."""
    return [(entry.split(None, 1)[0], [(name, content.strip()) for name, content in FIELD_LINE.findall(entry)])
            for entry in ENTRY.split(text)[1:]]


def names(field: str) -> list:
    return [] if field == "none" else [name.strip() for name in field.split(",")]


class QuestionBankTest(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        text = BANK.read_text(encoding="utf-8")
        cls.entries = entries(text)
        cls.field_lines = field_lines(text)
        cls.depends_on = {qid: [name for field in fields for name in names(field)]
                          for qid, fields in cls.entries}

    def test_the_number_of_questions_is_the_one_stated(self):
        for path, pattern in COUNT_STATED.items():
            if not path.exists():  # SETUP.md tells researchers to delete .github/README.md in their project
                continue
            with self.subTest(file=path.relative_to(helpers.ROOT).as_posix()):
                stated = re.findall(pattern, path.read_text(encoding="utf-8"))
                self.assertTrue(stated, "the number of questions is not stated here, or in other words")
                self.assertEqual({int(number) for number in stated}, {len(self.entries)})

    def test_every_question_has_its_fields_in_order(self):
        self.assertTrue(self.field_lines)
        for qid, lines in self.field_lines:
            with self.subTest(question=qid):
                self.assertEqual([name for name, _ in lines], FIELDS)
                self.assertEqual([name for name, content in lines if not content], [], "empty")

    def test_every_id_in_the_text_of_a_question_exists(self):
        # Only the letters that the bank uses: "F1" is a metric, not a question. A step ("C3") exists
        # if one of its questions does.
        letters = "".join(sorted({qid[0] for qid in self.depends_on}))
        mention = re.compile(rf"\b[{letters}]\d+(?:\.\d+)?\b")
        known = set(self.depends_on) | {qid.split(".")[0] for qid in self.depends_on}
        for qid, lines in self.field_lines:
            with self.subTest(question=qid):
                self.assertEqual([(name, found) for name, content in lines if name != "Source"
                                  for found in mention.findall(content) if found not in known], [])

    def test_every_question_has_an_id_and_a_depends_on_line(self):
        self.assertTrue(self.entries)
        self.assertEqual(len(self.depends_on), len(self.entries), "an ID is used twice")
        for qid, fields in self.entries:
            with self.subTest(question=qid):
                self.assertIsNotNone(ID.fullmatch(qid))
                self.assertEqual(len(fields), 1, 'one "Depends on" per question')
                for name in names(fields[0]):
                    self.assertIsNotNone(ID.fullmatch(name), f'"{name}": give "none" or IDs separated by commas')

    def test_every_id_on_a_depends_on_line_exists(self):
        for qid, needed in self.depends_on.items():
            with self.subTest(question=qid):
                self.assertEqual([name for name in needed if name not in self.depends_on], [])

    def test_no_question_depends_on_itself(self):
        self.assertEqual([qid for qid, needed in self.depends_on.items() if qid in needed], [])

    def test_no_cycle(self):
        # Answer, again and again, every question that waits for nothing. What is left at the end
        # is in a cycle or depends on one. Unknown IDs are left to the test above.
        waiting = {qid: {name for name in needed if name in self.depends_on}
                   for qid, needed in self.depends_on.items()}
        while True:
            free = {qid for qid, needed in waiting.items() if not needed}
            if not free:
                break
            waiting = {qid: needed - free for qid, needed in waiting.items() if qid not in free}
        self.assertEqual(waiting, {}, "these questions wait for one another and could never be asked")


if __name__ == "__main__":
    unittest.main()
