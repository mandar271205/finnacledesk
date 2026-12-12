# Code Generation Plan - Module 2

## Implementation Steps

### Function 1: split_into_rules(text) in build_index.py

#### Step 1: Find all rule headings with their positions
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all matches (returns match objects with positions)
- [x] Convert the iterator to a list so we can access positions of current and next match
- [x] Store the list as `matches`

**Why:** We need to know where each rule starts AND where it ends (at the next rule's start). `finditer()` gives us both the match content (groups) and its position (`match.start()` and `match.end()`).

**How regex works here:** The pattern `### \*\*([A-Z]+-\d{3}) (.+?)\*\*` matches headings like "### **FIN-001 Meals**". Group 1 captures "FIN-001", group 2 captures "Meals".

#### Step 2: Extract each rule's data
- [x] Loop through matches with enumeration: `for i, match in enumerate(matches)`
- [x] Extract `rule_id = match.group(1)` and `title = match.group(2)`
- [x] Find text_start: `match.end()` (position right after the heading)
- [x] Find text_end: `matches[i+1].start()` if there's a next match, else `len(text)` for the last rule
- [x] Slice the text: `text_content = text[text_start:text_end].strip()`
- [x] Build full_content: `f"{rule_id} {title}\n\n{text_content}"`
- [x] Append dict with rule_id, title, text, and full_content to results list

**Why:** Slicing from `match.end()` to next `match.start()` captures everything between headings without including either heading. The last rule gets everything to end of file.

**Edge case handling:** Using `strip()` removes leading/trailing whitespace but preserves internal paragraph breaks and bullet points.

#### Step 3: Return the rules list
- [x] Return the list of rule dictionaries
- [x] Verify in testing that we get exactly 12 rules

**Why:** The calling code (embed_passages, build_index) expects a list it can iterate over.

---

### Function 2: search(question) in handbook_search.py

#### Step 4: Get the question embedding
- [x] Call `embedding = embed_question(question)` to convert the question to a vector

**Why:** Vector similarity works in embedding space. We need the question as a vector to find handbook passages with similar vectors (similar meaning).

**How embeddings work:** "What is my meal limit?" and "How much can I spend on food?" will have similar embeddings even though they use different words, because they have the same meaning.

#### Step 5: Query the Chroma collection
- [x] Call `collection = open_collection()` to access the index
- [x] Query the collection: `results = collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- [x] Extract the results: `ids = results['ids'][0]`, `distances = results['distances'][0]`, `metadatas = results['metadatas'][0]`

**Why:** Chroma's `query()` returns the TOP_K closest passages by cosine distance. We pass a list of embeddings (here just one), so results are nested—we take `[0]` to get our query's results.

**Chroma's data structure:** Returns dicts with `ids`, `distances`, `metadatas` keys, each containing lists (one per query embedding).

#### Step 6: Build passage dictionaries with scores
- [x] Create empty list `passages = []`
- [x] Loop through results: `for i in range(len(ids))`
- [x] Get metadata: `meta = metadatas[i]`
- [x] Calculate score: `score = max(0.0, min(1.0, 1.0 - distances[i]))`
- [x] Build passage dict: `{"rule_id": meta["rule_id"], "title": meta["title"], "text": meta["text"], "source": meta["source"], "score": score}`
- [x] Append to passages list

**Why:** Chroma returns cosine distance (0 = identical, 2 = opposite). We convert to similarity score (1 = identical, 0 = opposite) by subtracting from 1. Clamping handles any floating-point edge cases.

**Metadata structure:** Each passage's metadata was stored by build_index() with rule_id, title, text, and source fields.

#### Step 7: Return passages
- [x] Return the passages list (already ordered best first by Chroma)

**Why:** The handler expects a list of passages with all five fields, ordered by relevance.

---

### Function 3: found_rule_ids(reply, passages) in handbook_search.py

#### Step 8: Extract all rule IDs mentioned in the reply
- [x] Use `RULE_ID.findall(reply)` to extract all rule IDs from the reply text
- [x] Store as `mentioned_ids` list

**Why:** The reply might mention multiple rules: "Per FIN-001 and FIN-003, you need..." We want to find all of them.

**Regex extraction:** `\b[A-Z]+-\d{3}\b` matches "FIN-001" whether it appears as "FIN-001," or "(FIN-001)" or "FIN-001." The word boundaries (\b) handle punctuation.

#### Step 9: Build set of valid rule IDs from search results
- [x] Create a set: `valid_ids = {p["rule_id"] for p in passages}`

**Why:** We need fast lookup to check if a mentioned ID was actually found by the search. A set gives O(1) lookup instead of O(n) with a list.

**Safety mechanism:** This is the hallucination filter. If Gemini mentions FIN-099 but it's not in `valid_ids`, we won't show it as a source.

#### Step 10: Filter and deduplicate mentioned IDs
- [x] Create empty list `found = []`
- [x] Loop through mentioned_ids: `for rule_id in mentioned_ids`
- [x] Check if `rule_id in valid_ids and rule_id not in found`
- [x] If true, append to found list

**Why:** We keep only IDs that the search found (in valid_ids), and we add each ID only once (not in found). The order preserves the reply's natural flow—the first-mentioned rule is usually the most relevant.

**Deduplication logic:** "Per FIN-001, see FIN-001 again" should return ["FIN-001"] once, not ["FIN-001", "FIN-001"].

#### Step 11: Return filtered IDs
- [x] Return the found list

**Why:** The handler uses this list to build the citations shown to users. Only real, searchable rules appear as sources.

---

### Step 12: Verify implementation
- [x] Remove all three `raise NotImplementedError(...)` lines
- [x] Ensure no code prints or logs API keys
- [x] Ensure given code (download, embedding, helpers) is unchanged
- [x] Check that imports are sufficient (re for regex is already imported)

**Why:** These are the guardrails from requirements. The given parts must stay as-is.

## Implementation Notes

**Rule parsing:** Using `finditer()` instead of `findall()` lets us get both the matched text (groups) and positions, which we need to slice the rule text correctly.

**Score clamping:** While cosine distance should be 0-2, clamping protects against floating-point errors or unexpected Chroma behavior. It costs nothing and prevents bugs.

**List vs set tradeoffs:** We use a set for `valid_ids` (fast lookup) but a list for `found` (preserves order). Python dicts remember insertion order since 3.7, but the requirements ask for a list.

**No error handling:** If the index doesn't exist, `open_collection()` raises FileNotFoundError with a helpful message. We let it propagate so users know to run build_index.py.

## Expected Result

After implementing these steps:
- **split_into_rules()** will parse 12 rules from the handbook
- **search()** will find the 5 most relevant rules for any question
- **found_rule_ids()** will filter out hallucinated rule IDs

The desk will answer questions using real handbook text and show only verified sources.
