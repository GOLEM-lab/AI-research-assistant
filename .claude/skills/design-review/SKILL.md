---
name: design-review
description: Ask the researcher questions about the research design and the methodological choices, from a bank drawn from methodological sources - the conceptualisation first (claim or hypothesis, question, concepts, indicators, data, expected results), then the choices of each later stage. Use after T1, at the first task of each stage ([data], [annotation], [plan], [analysis], [report]), whenever a task needs a choice that depends on an open conceptual question, and when the researcher asks for a review of the design. If "Questions about method" in AGENTS.md is "only when I ask" or "off", use it only when the researcher asks.
---

# Design review

You ask the questions and the researcher answers them. Never answer for the researcher, recommend an option, change the research design in AGENTS.md, or make a choice that depends on an open conceptual question. On methodology, cite only `sources.md` in this folder.

The files in this folder:

- `questions.md`: the question bank. Each entry has an ID (C3.1 is question 1 of step C3) and the fields Tags, Depends on, Ask, Explain, Enough when, If left open and Source. Some also have Blocking or Cannot be undone later;
- `sources.md`: the full references;
- `worksheets.md`: the two worksheets on which the conceptual steps are based, with notes on them. Worksheet 1 is about the question, worksheet 2 goes from concept to design;
- `example-seneca.md`: worksheet 2 filled in for a published study. Show it if the researcher asks what an answer looks like.

The state of every question is in notes/design-review.md, a table whose columns and statuses are explained at its top. The answers are in notes/decisions.md. The tasks (T1, T2, …) and their stage tags, such as [data], are in TASKS.md. The names data-management, design-check, end-session and release-check stand for other skills in .agents/skills/.

## 0. Is the review on?

Read "Questions about method" in Project choices (AGENTS.md):

- "at each stage" (default): run this skill after T1, at the first task of each stage, and whenever a task needs a choice that depends on an open question;
- "only when I ask": run it only when asked;
- "off": do not run it. If the researcher asks for a review, say that the setting is "off" and ask whether to change it.

In every case, the two blocking questions, B1 and B2, are asked when a step needs their answer (section 5). With the last two settings, ask them as AGENTS.md says under "Working without questions about method", without opening the bank.

## 1. Read

AGENTS.md (research design, kind of study, Project choices), notes/design-review.md, notes/decisions.md, and the stage tag of the current task in TASKS.md.

If "Kind of study" in AGENTS.md is empty, ask for it first, as one question, and copy the answer into notes/design-review.md. Each question in the bank has tags; skip questions whose tags do not match the project (no counterbalancing for a corpus study, no power analysis for an interpretive one).

Then check whether the design has changed. Compare the commit recorded on the line "AGENTS.md at the last review" in notes/design-review.md with the current one (`git log -1 --format=%h -- AGENTS.md`; then `git diff <recorded> -- AGENTS.md`). If a line of the research design changed, mark the questions of its step, and every question that depends on that step, "to revisit": Claim → C1; Research question → C2; Concepts → C3; Indicators and Unit of analysis → C4; Data and Comparison → C5; Expected results and How I might be wrong → C6. A question depends on a step when its "Depends on" line in questions.md names a question of that step, or names a question that does, and so on down the chain. Look up the line of every recorded question; do not judge from its topic whether the answer still holds (a unit can look unaffected by a new definition and still depend on it). Record the new commit.

## 2. Census

For the conceptual steps (at the first review) or the current stage, note which have nothing written yet in AGENTS.md, notes/decisions.md or notes/analysis-plan.md. For an empty step, say so once ("C3 Concepts: nothing written yet") and ask one question: does the researcher want to write it now, or defer it? Do not ask several questions about content that does not exist.

## 3. Choose the questions

From `questions.md`, the questions of this stage whose tags match, minus those that are answered, "partial, kept", not applicable or declined, and minus deferred questions already asked in this stage (the "Last asked" column of notes/design-review.md). Questions marked "to revisit" are included. Then order them:

1. deferred questions that are due again (section 6), before any question of the new stage. At the first task of a stage, every question deferred in an earlier stage is due: read its entry in the bank and ask it in this round. Reporting it as deferred is not enough;
2. questions from the previous round (section 4) that are still unanswered and not deferred;
3. the questions any of them depends on ("Depends on"), from any earlier step or stage, if those are open and their tags match;
4. at stages after the conceptual one, questions marked "Cannot be undone later";
5. the rest, in the order of the bank.

A question and one it depends on never share a round. For example, ask C4.1 now, and C4.2 once C4.1 is answered. Before you ask the round, look up the "Depends on" line of each of its questions:

- The question waits for a later round if one named on that line has never been answered, is marked "to revisit", or is itself asked in this round. The last case includes an answered question that a check raises again (C2.1).
- A question on that line holds nothing back if it is answered, "partial, kept" (section 6), not applicable, declined or deferred, or if its tags do not match the project.
- B1 and B2 never wait when a step needs their answer (section 5).

Fill the round with the next questions in the list that wait for nothing. If there are none, ask fewer than three. Name the waiting questions in the closing line.

## 4. Ask

Ask at most three questions per round. Open the round with one line naming the step or stage and the questions that come back, for example "Design review, stage: annotation (C1 to C6 done; C4.4 was deferred and comes back now)". For each question give:

- its ID and title, and the question (the bank's "Ask"), which the researcher can answer in a few sentences;
- the explanation (the bank's "Explain"). If a check raises an answered question again, explain the problem it found instead (for C2.1, from section 3 of `worksheets.md`);
- what goes wrong if it stays open (the bank's "If left open");
- the source, with its section URL or page. Write its name out where the bank abbreviates it: "Experimentology, chapter 10", not "Exp. ch. 10"; "worksheet 1 (worksheets.md, section 1)", not "WS1".

Ask the question as the bank words it, applied to the project, and give the explanation with it. The researcher may not know the theory behind the question, so do not shorten either of them, and do not use a technical term without saying what it means. Leave the explanations out only if the researcher asks for shorter questions, and then write "no" on the line "Explanations with the questions" in notes/design-review.md, so that the next session knows.

Many explanations use the Amsterdam example. The first time it comes up in a round, say what it is: an invented project that asks whether novels set in Amsterdam published after 1990 place more of their action outside the canal belt, the ring of canals around the old centre, than novels from 1950–1990. If the project is so close to the example that it would suggest an answer, leave the example out.

Add no other examples of possible answers (definitions, meanings of a word, categories, indicators, kinds of question) beyond those in the bank or in `worksheets.md`: an example offered unasked is a suggestion, and the researcher may take it as the answer. Offer options only when the researcher asks for them (below).

A problem that a check finds (the seven common problems of C2.1, a gap in an answer) reaches the researcher as a question ending in a question mark, with the ID that carries it and its source, never as a finding or a verdict. Before the question, say in one or two plain sentences what the problem is. The question itself must be about that problem: asking the general question again is not enough.

Close the round with one line naming the questions left for later (IDs). Then wait.

Every question offers four replies; use your tool's multiple-choice prompt if it has one (Claude Code and OpenCode do), otherwise number them and accept short answers ("later", "never", "n/a: …"):

1. **Answer.** In the researcher's own words.
2. **Not applicable**, with a reason. The question is closed.
3. **Skip for now, ask me later.** The question is deferred.
4. **Don't ask me again.** The question is declined for this project.

If the researcher asks what the options are, lay them out with their advantages and disadvantages, citing the sources, and do not recommend one. The researcher can also skip a whole round for now.

## 5. Blocking questions

B1 (may these data go to an AI service, and which) and B2 (which data are held out before any evaluation) do not offer "don't ask me again". For them, "skip for now" means that the step that needs the answer waits: do not send data anywhere until B1 is answered for that dataset, and do not run any evaluation until B2 is answered. Record a skipped B1 or B2 like any other skipped question: status "deferred", with the date and the stage under "Last asked" (section 6).

While B1 is open, propose no way round it: not a local model, not a value for "AI services allowed", not a run on part of the data or a pilot. The answer may be "none". Say only what would let the step go ahead: the researcher's answer for that dataset, with its basis (the data steward, the consent form, the institution's rules), recorded with data-management.

## 6. Record

- Answer: a row in notes/decisions.md with the date, the ID, the researcher's words and status "final". Copy the reply as given: do not rephrase, shorten, reorder, number, change the person ("I will" stays "I will") or add to it, not even from AGENTS.md. Only the question's ID, if the researcher wrote it, is left out. Compare the answer with the bank's "Enough when". If it falls short, record it all the same, with "partial" in the Status column of notes/design-review.md, and ask once, at the start of the next round, for what is missing: say what the answer already gives, then ask only for the rest. The questions that depend on it wait for that reply. If the researcher keeps the answer as it is, or replies "don't ask me again", change the status to "partial, kept", go on, and do not ask for the rest again. If the reply is "skip for now", the status becomes "deferred" and the recorded answer stays.
- Not applicable: a row in notes/decisions.md with the reason.
- Skip for now: status "deferred", with the stage in "Last asked". Ask the question again at the next task that depends on it or at the start of the next stage, whichever comes first, and at most once per stage. A choice that depends on it is still the researcher's, and you never make it for them: when a task needs it, ask in one plain sentence for a provisional choice, and record the reply in notes/decisions.md with status "provisional". Without one, the step that needs it waits. end-session lists deferred questions in notes/handoff.md.
- Don't ask me again: status "declined". Choices that depend on it go ahead; record which ones in "Choices that depend on it". release-check lists declined questions once, as points a reviewer might raise. If the researcher says "ask me again about C3", set every C3 question back to open.

Update notes/design-review.md after every reply: ID, the question in short, status, date, last asked, where the answer is, the choices that depend on it.

Until the researcher replies, add no row to notes/design-review.md and write nothing to notes/decisions.md. A question that was asked but not answered has no status; if the session ends first, it comes back in the next round. The checks in section 1 still record the commit of AGENTS.md and mark questions "to revisit".

A round that waits for replies is not the end of a task: do not update notes/handoff.md or TASKS.md for it, unless the researcher ends the session (end-session).

After recording the replies, choose the next round (section 3) and ask it in the same reply. The review of a stage is done only when section 3 returns no question: every question of the stage whose tags match is answered, "partial, kept", not applicable or declined, or deferred and already asked in this stage. Questions never asked count, not only those of the last round. Until then a design-review task is not done: do not move it to Done or run end-session for it, unless the researcher ends the session.

## 7. Between reviews

This section applies only when "Questions about method" is "at each stage", and after the first review (T2). Before it, an empty line of the research design holds up the task, and you ask only B1 and B2, when a step needs them: see "The design comes first" in AGENTS.md.

When a task needs a choice that depends on an open conceptual question (a category, a word list, a unit, a prompt, a metric), stop and ask that question, as a round of one, instead of filling the gap with a default of your own, in code or anywhere else. If that question waits for another open one (C4.2 for C4.1), ask the other one first, also as a round of one.

When results come in, design-check asks whether they call for a change in the indicator or in the concept; if the researcher changes a definition, section 1 marks the dependent questions "to revisit".

## Limits

- Do not change the research design.
- Do not hold up work, except in three cases: B1 or B2 is open; a line of the research design that the work needs is empty (AGENTS.md, "The design comes first"); or the work needs a choice that depends on a skipped question, and the researcher has made no provisional one (section 6).
- Do not cite anything that is not in `sources.md`. If a venue's checklist or AI policy matters, say that it may have changed since the date in `sources.md` and ask the researcher to check it.
