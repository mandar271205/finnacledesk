# Execution Plan - Module 2

## Files to Change

### 1. `build_index.py`
**Function:** `split_into_rules(text)`

**What:** Parse the cleaned handbook markdown into a list of rule dictionaries.

**Why:** This is the first step in the RAG pipeline. The handbook is a single markdown document, but we need each rule as a separate searchable unit so users can get specific, cited answers.

**Changes:**
- Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings and their positions
- For each match, extract rule_id (group 1) and title (group 2)
- Slice the text from end of this heading to start of next heading (or EOF)
- Strip whitespace from the extracted text
- Build the full_content string: "{rule_id} {title}\n\n{text}"
- Return list of dicts with rule_id, title, text, and full_content

**What stays:** All imports, constants, download logic, clean_markdown(), embed_passages(), build_index(), and main().

### 2. `handbook_search.py`
**Function:** `search(question)`

**What:** Find the TOP_K most relevant handbook passages for a question.

**Why:** This is the retrieval step of RAG. Instead of Gemini answering from memory, we first find the actual handbook rules that are relevant, then give those to Gemini as context.

**Changes:**
- Call embed_question(question) to get the question's vector
- Call open_collection() to access the Chroma index
- Query the collection with the question vector, requesting TOP_K results
- For each result, extract metadata (rule_id, title, text, source) and distance
- Calculate score = max(0.0, min(1.0, 1.0 - distance))
- Build passage dicts with all fields including score
- Return list of passages (already ordered best first by Chroma)

**What stays:** All imports, constants, open_collection(), embed_question(), and found_rule_ids() signature.

### 3. `handbook_search.py`
**Function:** `found_rule_ids(reply, passages)`

**What:** Extract rule IDs from the reply, keeping only those the search actually found, in reply order.

**Why:** This prevents hallucinated citations. If Gemini mentions FIN-099 (which doesn't exist), it won't appear in the passages list, so we filter it out. Users only see real, verifiable sources.

**Changes:**
- Use RULE_ID.findall(reply) to extract all rule IDs mentioned in the reply
- Build a set of valid rule IDs from the passages list
- Filter the extracted IDs, keeping only those in the valid set
- Remove duplicates while preserving first-mention order
- Return the filtered list

**What stays:** All imports, constants, open_collection(), embed_question(), and search() signature.

## Tests to Write

No new test files. The existing `tests/test_module2.py` is locked and contains all required tests:
- `test_the_handbook_splits_into_its_12_rules` - verifies parsing finds 12 rules
- `test_each_rule_has_its_id_title_and_text` - verifies rule content extraction
- `test_the_closest_rule_comes_first` - verifies search ordering
- `test_passages_are_best_first_with_all_their_fields` - verifies score calculation and fields
- `test_only_rule_ids_the_search_found_are_kept` - verifies ID filtering logic
- `test_a_made_up_rule_is_never_shown_as_a_source` - verifies end-to-end hallucination prevention
- `test_live_the_meal_question_finds_fin_001` - optional live test with real API

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module2.py` - all tests pass (live test skipped)
2. **Build index:** `uv run build_index.py` - completes with "Rules indexed: 12"
3. **Real query test:** `uv run ask.py "What is my meal limit?" --as E012` - cites FIN-001
4. **Hallucination test:** `uv run ask.py "What does rule FIN-099 say?" --as E012` - no FIN-099 citation
5. **System check:** `uv run check.py` - all checks pass

## What We Will Not Do

- **No changes to given code:** handler.py, main.py, ui/, gemini_client.py, tests/test_module2.py remain unchanged
- **No changes to download/embedding:** The download logic, clean_markdown(), embed_passages(), and build_index() storage code stay as-is
- **No changes to helper functions:** open_collection() and embed_question() in handbook_search.py are given and stay unchanged
- **No new dependencies:** Use only the libraries already in pyproject.toml (chromadb at 1.5.9, google-genai, etc.)
- **No configuration changes:** .env, Chroma settings, and TOP_K constant stay as defined
- **No additional features:** No caching, no fuzzy matching, no rule ranking beyond cosine similarity
- **No error handling in found_rule_ids:** It's pure text processing; if passages is empty, return an empty list

## Work Estimation

This is one unit of work with three connected functions:
- **split_into_rules():** ~20 lines (regex matching, slicing, dict building)
- **search():** ~15 lines (embed, query, score calculation, dict building)
- **found_rule_ids():** ~10 lines (regex extraction, set filtering, deduplication)

Estimated completion: Single iteration with test verification at each step.

## How RAG Works Here

**Before RAG (Module 1):** User asks "What is my meal limit?" → Gemini answers from its training data → No way to verify the answer, might be outdated or wrong.

**With RAG (Module 2):**
1. **Retrieval:** Search the handbook for rules about meals → Find FIN-001
2. **Augmented:** Give FIN-001's text to Gemini as context in the prompt
3. **Generation:** Gemini answers based on FIN-001 → Answer cites FIN-001 as source
4. **Verification:** We show FIN-001 citation → Users can read the actual rule to verify

This makes the desk trustworthy: every answer is grounded in real policy, and users can check the sources themselves.
