---
name: end-session
description: Close a working session so that the next one, with any tool or model, can continue from the files. Use when the researcher says "end session", "wrap up" or "stop here", or when a task is done.
---

# End session

1. If anything is unfinished or failed, say so first.
2. TASKS.md: move the task to Done if its "Accept:" check passed, or leave it in Doing with one line on what is missing. New ideas go to the Inbox only.
3. notes/ai-log.md: add one row with the date, the tool and its version, the model, the task ID, and what you did (files created or changed, counts, run folders). Leave "Commit" and "What I checked" empty: the researcher fills them in.
4. notes/handoff.md: overwrite it with the current state, under the headings already in the file. Write for a reader who was not in this session and may be another tool or model: name files, numbers, run folders and commands, and do not refer to "what we discussed". Under "Deferred questions (design-review)", list the IDs still deferred, from notes/design-review.md.
5. Show the output of `git status` and `git diff --stat`. List any file you created outside code/, annotation/, results/, data/processed/, paper/ and notes/. Check:
   - a new script is in code/run_all.py and under "Files" in README.md;
   - a table or figure for the paper has a row in "Results map";
   - a new run folder has its README.md and config, and a row under "Runs" in README.md;
   - if a file in .agents/skills/ changed, the copy for Claude Code is refreshed: `python3 setup_project.py --skills-only`.
6. Commits: follow Project choices in AGENTS.md. If it is "the agent does not commit", or still [choose], propose a commit message of the form "T<number>: <what changed>" and stop: the researcher reviews the changes and commits. If it is "the agent commits on a work branch", commit there with that message, never on main, and never push.
