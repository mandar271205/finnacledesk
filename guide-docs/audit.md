# Module 2 Audit Trail

## Start, 2026-12-12T07:25:29Z
**Student said:**
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how retrieval-augmented generation (RAG) works, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Module 1 works: every message reaches `handle(message, asker)` in `handler.py`, which asks Gemini and shows the reply with its token counts.

In this module the desk answers Finance questions from the company's handbook instead of from Gemini's memory. A finance team must be able to check every answer, so the desk finds the handbook rules closest to the question, gives them to Gemini, and shows as sources only the rules that the search really found. A rule ID that Gemini makes up, such as FIN-099, must never appear as a source.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `build_index.py`: downloads the handbook (falling back to the saved copy in `handbook/`), cleans it, embeds each rule with Gemini (one `types.Content` per text) and stores it in Chroma. Only `split_into_rules()` is yours; it uses the given `RULE_ID_PATTERN`.

- `handbook_search.py`: `open_collection()` opens the index, and `embed_question()` turns a question into a vector. `search()` and `found_rule_ids()` are yours.

- `handler.py`: searches the handbook, gives the passages to Gemini, and uses `found_rule_ids()` to decide which rules to show as sources.

- `tests/test_module2.py`: the tests your work must pass. They use the saved handbook, a fake embedder and a throwaway index, so they need no key. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill three functions, as their docstrings describe:

1. `split_into_rules(text)` in `build_index.py`: one passage per rule, with rule_id, title, text and full_content.

2. `search(question)` in `handbook_search.py`: the TOP_K closest passages, best first, each with a score from 0 to 1.

3. `found_rule_ids(reply, passages)` in `handbook_search.py`: the rule IDs the reply names that the search found, in the order the reply first names them.

</task>

<rules>

- A rule's text runs from the end of its heading to the start of the next heading, so no rule swallows the next one.

- The score is 1 minus the cosine distance that Chroma returns, kept between 0 and 1.

- `found_rule_ids()` is plain Python: no AI call. An ID the search didn't find is never returned.

- Don't change the given helpers, the download or the embedding, and keep `chromadb` at 1.5.9 as pinned. If you think a version is wrong, check PyPI rather than your memory.

- Keys stay in `.env`; never print them.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module2.py` passes (the live test is skipped).

2. `uv run build_index.py` ends with "Rules indexed: 12".

3. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001, and its citations list only FIN-001 or other rules the reply names.

4. `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099.

5. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the three functions; suggest anything more at the end in one line instead of building it.

</how_we_work>
```

**Done:** Read the module prompt, existing code (build_index.py, handbook_search.py, handler.py), tests, and checklist.

**Decision:** Starting Module 2 - implementing RAG with split_into_rules(), search(), and found_rule_ids().

## Start approved, 2026-12-12T07:27:11Z
**Student said:** "Approve and continue."
**Done:** Moving to Requirements stage.
**Decision:** Proceeding to write requirement verification questions.

## Requirements, 2026-12-12T07:29:35Z
**Student said:** "I've answered all the questions. Please continue."
**Done:** Wrote requirements.md based on the verified answers.
**Decision:** Checking requirements against checklist before requesting approval.

## Requirements approved, 2026-12-12T07:31:01Z
**Student said:** "Approve and continue."
**Done:** Requirements approved. Moving to Execution plan stage.
**Decision:** Writing execution plan for implementing the three RAG functions.

## Execution plan approved, 2026-12-12T07:32:18Z
**Student said:** "Approve and continue."
**Done:** Execution plan approved. Moving to Code generation plan stage.
**Decision:** Writing code generation plan with detailed implementation steps.

## Code generation plan approved, 2026-12-12T07:33:58Z
**Student said:** "Approve and continue."
**Done:** Code generation plan approved. Moving to Code and test run stage.
**Decision:** Implementing the three RAG functions and running all tests.

## Code and test run complete, 2026-12-12T07:47:02Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE \"AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_\". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message \"Module 2: answers from the handbook\"."
**Done:** Implemented split_into_rules(), search(), and found_rule_ids(). All tests pass: 6 unit tests passed, index built with 12 rules, meal query cites FIN-001, FIN-099 query shows no citation (hallucination prevented), all 8 system checks pass.
**Decision:** Updating guide-state.md and audit.md, then staging files and checking for keys before commit.

## Finish, 2026-12-12T07:48:02Z
**Student said:** (commit request)
**Done:** Key check on staged files found nothing (the result you want, even with the red cross). Committed with message "Module 2: answers from the handbook". Commit 5b2d541 adds split_into_rules(), search(), found_rule_ids() implementations and all guide-docs.
**Decision:** Module 2 complete.
