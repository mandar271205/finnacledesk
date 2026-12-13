# Requirement Verification Questions - Module 2

## Question 1: Handling content after the last rule
The handbook has 12 rules (FIN-001 through AUTO-001), and after the last rule there's a "How to claim" section. Should we:
- **A. Stop at the last rule heading and ignore everything after** (recommended)
- B. Include the "How to claim" section as part of AUTO-001's text
- C. Create a 13th pseudo-rule for "How to claim"
- D. Other (please describe)

**Recommendation:** A - The pattern matches only headings with rule IDs (letters + hyphen + digits). Content without a rule ID isn't a rule and shouldn't be indexed. The last rule's text should run to the end of file.

[Answer]: D. Run each rule's text from the end of its heading (found with the given RULE_ID_PATTERN) to the start of the next rule heading, or to the end of the handbook for the last rule (AUTO-001), so no rule runs into the next rule and no 13th rule is created for sections without a rule ID. Also, skip any section without a valid rule ID.

---

## Question 2: Whitespace in rule text
When extracting a rule's text (from end of heading to next heading), should we:
- A. Keep all whitespace as-is
- **B. Strip leading and trailing whitespace only** (recommended)
- C. Normalize all internal whitespace (collapse multiple spaces/newlines)
- D. Other (please describe)

**Recommendation:** B - Strip the edges so we don't store extra blank lines, but keep the internal formatting (paragraph breaks, bullet lists) since the markdown structure matters for readability.

[Answer]: B. Strip leading and trailing whitespace only (`.strip()`), preserving internal formatting.

---

## Question 3: Score range when distance is negative
Chroma returns cosine distance, which should be 0 to 2. The score is 1 - distance. If distance is somehow negative or > 2, should we:
- A. Let the score go outside [0, 1]
- **B. Clamp the score to [0, 1] using max(0, min(1, score))** (recommended)
- C. Raise an error
- D. Other (please describe)

**Recommendation:** B - The docstring says "score from 0 to 1". Clamping handles any floating-point edge cases gracefully and ensures the confidence calculations in handler.py never see unexpected values.

[Answer]: B. Clamp the score to [0, 1] using max(0.0, min(1.0, 1.0 - distance)), so higher score always means a closer match, and return results best first in the order Chroma returns them. Also, return an empty list only when the search finds nothing; if the index hasn't been built, the given open_collection() raises FileNotFoundError asking to run build_index.py, and search() must NOT catch or hide that error.

---

## Question 4: Ordering of found_rule_ids
When the reply mentions the same rule ID multiple times, should we:
- **A. List each ID only once, in the order it first appears** (recommended)
- B. List each ID every time it appears (with duplicates)
- C. List IDs in the order they appear in the search results
- D. Other (please describe)

**Recommendation:** A - The docstring says "in the order the reply first names them", and handler.py expects a list of unique IDs. Keeping only the first occurrence preserves the reply's natural flow (most important rule mentioned first).

[Answer]: A. List each ID only once, in the order the reply first names it, and keep only IDs that the search's passages returned. Use plain Python only — never make an AI call in found_rule_ids().

---

## Question 5: Case sensitivity in found_rule_ids
Should rule ID matching be:
- A. Case-sensitive (FIN-001 matches, but fin-001 or Fin-001 do not)
- **B. Case-insensitive (FIN-001, fin-001, and Fin-001 all match)** (recommended)
- C. Normalize to uppercase before matching
- D. Other (please describe)

**Recommendation:** A - The RULE_ID pattern uses `[A-Z]+-\d{3}` (uppercase only), and the handbook consistently uses uppercase. Gemini's output should match the handbook's convention. Keep matching strict to avoid false positives.

[Answer]: A. Case-sensitive exact match, matching the given RULE_ID pattern (`\b[A-Z]+-\d{3}\b`) in handbook_search.py.

---

## Question 6: Handling multiple rule ID formats
If the reply mentions a rule with extra text like "FIN-001:" or "(FIN-001)" or "FIN-001,", should we:
- **A. Use the RULE_ID regex pattern (\b[A-Z]+-\d{3}\b) which captures just the ID** (recommended)
- B. Require exact match with no surrounding punctuation
- C. Strip common punctuation before matching
- D. Other (please describe)

**Recommendation:** A - The given RULE_ID pattern already uses word boundaries (\b) which will correctly extract FIN-001 from "FIN-001," or "(FIN-001)". This is the standard regex approach and matches how IDs appear in natural text.

[Answer]: A. Use the given RULE_ID regex pattern (`\b[A-Z]+-\d{3}\b`) in handbook_search.py to extract rule IDs cleanly even around punctuation.

---

## Assumptions

1. **Handbook structure:** The cleaned handbook always starts with headers and metadata, then rules appear with the pattern `### **RULE-ID Title**`. Each rule has at least one line of text.

2. **Embedding consistency:** The embeddings for passages (RETRIEVAL_DOCUMENT) and questions (RETRIEVAL_QUERY) are compatible for cosine similarity comparison, as documented in Gemini's embedding API.

3. **Chroma collection:** The collection already exists when `search()` is called (build_index.py ran successfully), and uses cosine distance metric as specified in build_index.py.

4. **Search results ordering:** Chroma's `query()` returns results ordered by distance (closest first), so we don't need to re-sort them.

5. **Rule ID uniqueness:** Each rule ID appears exactly once in the handbook. No two rules share the same ID.

6. **Full content format:** The `full_content` field should be "{rule_id} {title}\n\n{text}" as specified in the docstring, which will be embedded and stored in Chroma.

7. **TOP_K constant:** We always return exactly TOP_K results (5) unless fewer rules exist in the index, which won't happen with the 12-rule handbook.
