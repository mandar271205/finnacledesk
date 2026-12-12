# Requirements - Module 2: RAG over the Finance Handbook

## Goal
Implement three functions to enable retrieval-augmented generation (RAG): parse the handbook into searchable rules, find the most relevant rules for a question, and filter citations to show only real rule IDs. This prevents hallucinated sources and ensures every answer is verifiable against the actual handbook.

## Functional Requirements

### FR1: Split handbook into individual rules
Implement `split_into_rules(text)` to parse the cleaned handbook markdown into 12 separate rule passages. Each rule starts with a heading that matches `RULE_ID_PATTERN` (e.g., "### **FIN-001 Meals**"). Extract the rule ID (group 1: "FIN-001") and title (group 2: "Meals"). The rule's text runs from the end of its heading to the start of the next rule's heading (or end of file for the last rule). Strip leading and trailing whitespace from the text.

**Why:** Each rule becomes one searchable passage in the vector database. Splitting correctly ensures no rule swallows the next one, and each rule can be found and cited independently.

**Test:** `test_the_handbook_splits_into_its_12_rules` verifies exactly 12 rules are found with valid IDs. `test_each_rule_has_its_id_title_and_text` checks FIN-001 contains "2,500" but not "FIN-003".

### FR2: Return full_content for embedding
For each rule, create a `full_content` field formatted as "{rule_id} {title}\n\n{text}". This is the text that will be embedded and stored in Chroma.

**Why:** Including the rule ID and title in the embedded text helps the semantic search find rules even when the question mentions the ID or title without describing the rule's content.

**Test:** `test_each_rule_has_its_id_title_and_text` verifies `full_content` starts with "FIN-001 Meals".

### FR3: Search for most relevant rules
Implement `search(question)` to find the TOP_K (5) handbook passages most relevant to the question. Use `embed_question(question)` to get the question's vector, `open_collection()` to access the Chroma index, then query the collection with the question vector. Return passages in order of relevance (best match first).

**Why:** Vector similarity (embeddings + cosine distance) finds rules by meaning, not just keywords. If someone asks "What's my meal limit?", the search finds FIN-001 even though "limit" appears in many rules.

**Test:** `test_the_closest_rule_comes_first` verifies the fake embedder points at FIN-003 and it comes first.

### FR4: Calculate similarity scores
For each passage, convert Chroma's cosine distance to a score from 0 to 1 using the formula: `score = 1 - distance`. Clamp the score to [0, 1] using `max(0.0, min(1.0, score))` to handle any edge cases.

**Why:** A score of 1 means the question and passage point in exactly the same direction (perfect match). A score near 0 means they're unrelated. The handler uses these scores to show confidence levels ("verified" for 0.7+, "partial" for lower scores).

**Test:** `test_the_closest_rule_comes_first` checks score > 0.99 for a near-perfect match. `test_passages_are_best_first_with_all_their_fields` verifies scores are in [0, 1] and descending order.

### FR5: Include all required fields
Each passage dict must have: `rule_id`, `title`, `text`, `source` (all from Chroma metadata), and `score` (calculated from distance).

**Why:** The handler needs `rule_id` and `score` for filtering and confidence. The UI shows `title`, `text`, and `source` to users as citations.

**Test:** `test_passages_are_best_first_with_all_their_fields` checks all five fields are present.

### FR6: Extract rule IDs mentioned in reply
Implement `found_rule_ids(reply, passages)` to find all rule IDs the reply mentions (using the RULE_ID regex `\b[A-Z]+-\d{3}\b`), keep only IDs that appear in the search's passages, and return them in the order the reply first mentions each one (no duplicates).

**Why:** This is the safety mechanism that prevents hallucinated sources. If Gemini mentions FIN-099 (which doesn't exist), it won't appear in `passages`, so it won't be shown as a citation.

**Test:** `test_only_rule_ids_the_search_found_are_kept` verifies FIN-099 is filtered out but FIN-001 is kept. `test_a_made_up_rule_is_never_shown_as_a_source` checks end-to-end that FIN-099 doesn't appear in citations.

### FR7: Use plain Python only for found_rule_ids
The function must use only regex and list operations—no AI calls, no embeddings, no external services. It's pure text processing.

**Why:** Filtering citations must be fast, deterministic, and free. Making an AI call here would add cost, latency, and unpredictability.

**Test:** Code review and test execution speed (runs in milliseconds).

## Guardrails

### G1: Rules don't overlap
Each rule's text must end before the next rule's heading starts. The regex finditer approach ensures we capture exact positions and don't let one rule's text include the next rule's heading.

**Enforcement:** Use `RULE_ID_PATTERN.finditer(text)` to find all rule positions, then slice the text between each match and the next. The last rule runs to end of file.

### G2: Search errors propagate
If the Chroma index doesn't exist, `open_collection()` raises `FileNotFoundError` with a helpful message. `search()` must not catch this error—let it bubble up so users see they need to run `build_index.py`.

**Enforcement:** No try-except around `open_collection()`. The given function already has the error message.

### G3: Scores always in valid range
Clamp all scores to [0, 1] even if Chroma returns unexpected distances. This protects the handler's confidence calculations from breaking.

**Enforcement:** Use `max(0.0, min(1.0, 1.0 - distance))` for every score calculation.

### G4: Only searched rule IDs can be cited
A rule ID that doesn't appear in the passages list can never be in the returned list from `found_rule_ids()`, regardless of what the reply says.

**Enforcement:** Create a set of valid IDs from passages, then filter the extracted IDs against that set.

### G5: Preserve given code
Don't modify: download logic, `clean_markdown()`, `embed_passages()`, `build_index()`, `open_collection()`, `embed_question()`, handler.py, or test files.

**Enforcement:** Only change the three specified functions in build_index.py and handbook_search.py.

## Success Criteria

1. **Unit tests pass:** `uv run pytest tests/test_module2.py` shows all tests passed (live test skipped without RUN_LIVE=1).

2. **Index builds:** `uv run build_index.py` ends with "Rules indexed: 12", confirming 12 rules were parsed, embedded, and stored.

3. **Real question works:** `uv run ask.py "What is my meal limit?" --as E012` returns a reply citing FIN-001, with citations showing only FIN-001 and any other rules the reply actually mentions.

4. **Hallucination blocked:** `uv run ask.py "What does rule FIN-099 say?" --as E012` returns a reply with no citation for FIN-099 (since the search never found it).

5. **Full system check:** `uv run check.py` reports PASS for all checks.
