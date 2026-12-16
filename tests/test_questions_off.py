"""Checks that the skills follow the setting "Questions about method" in AGENTS.md. A skill that
tells the agent to ask a question from the bank has to say what happens when the setting is "off"
or "only when I ask"; B1 and B2 are asked in every case."""

from __future__ import annotations

import re
import unittest

import helpers

SKILLS = helpers.ROOT / ".agents" / "skills"
AGENTS = helpers.ROOT / "AGENTS.md"
SETTING = "Questions about method"
SECTION = "Working without questions about method"
ALWAYS_ASKED = {"B1", "B2"}

BANK = (SKILLS / "design-review" / "questions.md").read_text(encoding="utf-8")
IDS = set(re.findall(r"(?m)^#### (\S+)", BANK)) - ALWAYS_ASKED


def asks_from_the_bank(text: str) -> bool:
    """True if a sentence has the word "ask" and names a question of the bank, by its ID or as
    "design-review question(s)". A sentence that only refers to an ID ("if M10 is answered,
    follow it") does not count."""
    for sentence in re.split(r"\n|(?<=[.?!])\s", text):
        if re.search(r"\bask\b", sentence, re.IGNORECASE):
            named = set(re.findall(r"\b[A-Z]\d+(?:\.\d+)?\b", sentence))
            if named & IDS or "design-review question" in sentence:
                return True
    return False


class QuestionsOffTest(unittest.TestCase):

    def test_the_rule(self):
        for text in ("Ask M4 (which coefficient) if it is open, and M7 once M4 is answered.",
                     "If C3.1 or C4.2 is open, ask it first, as a round of one.",
                     "For each item, ask the matching design-review questions that are still open."):
            self.assertTrue(asks_from_the_bank(text), text)
        for text in ("If design-review M10 or P2 is answered, follow it. Then ask before the full run.",
                     "Show the variation across runs when there is any (M10).",
                     "Ask B1 for every dataset, and B2 before an evaluation.",
                     "Ask the researcher which figure to change."):
            self.assertFalse(asks_from_the_bank(text), text)

    def test_every_skill_that_asks_mentions_the_setting(self):
        asking = []
        for path in sorted(SKILLS.glob("*/SKILL.md")):
            text = path.read_text(encoding="utf-8")
            if asks_from_the_bank(text):
                asking.append(path.parent.name)
                with self.subTest(skill=path.parent.name):
                    self.assertIn(SETTING, text, "this skill asks a question from the bank: say what it does when "
                                                 f'"{SETTING}" in AGENTS.md is "off" or "only when I ask"')
        self.assertTrue(asking, "no skill was found that asks: the rule no longer fits how the skills are worded")

    def test_what_the_skills_refer_to_is_in_agents_md(self):
        agents = AGENTS.read_text(encoding="utf-8")
        self.assertIn(f"\n| {SETTING} |", agents)
        referring = [path for path in sorted(SKILLS.rglob("*.md"))
                     if "evals" not in path.parts and SECTION in path.read_text(encoding="utf-8")]
        if referring:
            self.assertIn(f"\n## {SECTION}\n", agents, f"{referring[0].parent.name} refers to this section")


if __name__ == "__main__":
    unittest.main()
