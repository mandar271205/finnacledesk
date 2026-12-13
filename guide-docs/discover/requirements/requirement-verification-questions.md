# Requirement Verification Questions - Module 3a

## Question 1: Empty decided_by field handling
In the CSV, some claims (like EXP-0033) have an empty decided_by field. Should we:
- **A. Return empty string "" for empty fields** (recommended)
- B. Return None/null for empty fields
- C. Omit the field entirely from the JSON
- D. Other (please describe)

**Recommendation:** A - Keep all fields present in every claim for consistency. The AI model can better reason about structured data when the schema is uniform. Empty string matches the CSV format.

[Answer]: A. Return empty string "" for empty decided_by, and include every column from data/expense_claims.csv in each claim dict. Also read data/expense_claims.csv on every call so data is always current, and keep all dates as YYYY-MM-DD as in the file.

---

## Question 2: Sort order for "newest first"
When sorting claims newest first, which date field should we use?
- A. expense_date (when the expense occurred)
- **B. submitted_on (when the claim was submitted)** (recommended)
- C. Either, as long as consistent
- D. Other (please describe)

**Recommendation:** B - "newest first" for claims typically means most recently submitted, which is what employees check first. The test expects EXP-0031 before EXP-0027 for E012, and EXP-0031's submitted_on (2026-12-02) is after EXP-0027's (2026-11-21).

[Answer]: A. expense_date — sort newest first by expense_date, so "my last claim" is the first one. (Do not sort by submitted_on.)

---

## Question 3: Unknown employee handling
When an employee ID doesn't exist in the claims (like E999), should we:
- **A. Return an empty list []** (recommended)
- B. Raise an error saying employee not found
- C. Return None
- D. Other (please describe)

**Recommendation:** A - The test expects `claims_for("E999") == []`. An employee with no claims is valid (they haven't submitted any yet). Empty list is the natural response for "no matches".

[Answer]: A. Return an empty list [] for an employee with no claims or not in the file.

---

## Question 4: Amount field format
The CSV has amounts like 650, 4200. Should we return them as:
- **A. Numbers (int or float): 650, 4200** (recommended)
- B. Strings with currency: "₹650", "₹4200"
- C. Strings without currency: "650", "4200"
- D. Other (please describe)

**Recommendation:** A - Return numbers so the AI model can do math (sum claims, check limits, compare). The description says "amounts in rupees" to clarify the unit, but the JSON value should be numeric for computation.

[Answer]: A. Return amounts as whole numbers (int), as they are in data/expense_claims.csv, with no ₹ sign.

---

## Question 5: Error message when asker_id is missing
When ctx.request_context.meta has no asker_id, what error should we raise?
- **A. ValueError with message like "No asker identified in request"** (recommended)
- B. RuntimeError with similar message
- C. Custom exception type
- D. Other (please describe)

**Recommendation:** A - ValueError is the standard Python exception for "wrong value" (missing required data). The test checks that the error message contains "asker", so the message should clearly state the problem.

[Answer]: A. Raise ValueError with a message containing the word "asker", such as "No asker_id in request metadata". Read who is asking from _meta only using asker_id_from(ctx) or getattr(ctx.request_context.meta, "asker_id", None) (meta is an object, not a dict). Log to stderr via logger only, never print().

---

## Question 6: Input validation approach
To ensure the tool accepts no inputs, should we:
- **A. Create a Pydantic model with no fields (empty class)** (recommended)
- B. Use an empty dict {} for validation
- C. Add a parameter with no annotations
- D. Other (please describe)

**Recommendation:** A - Following the search_handbook pattern with SearchHandbookInput, we create a Pydantic model even if empty. This documents intent and makes the input schema explicit (no properties). The test verifies this.

[Answer]: A. Create an empty Pydantic BaseModel with no fields and validate inside the function body, while keeping ctx: Context as the tool function's ONLY parameter so the AI model sees no inputs at all (empty inputSchema properties). Write the docstring describing all returned fields and formats (dates YYYY-MM-DD, amounts in rupees) and that the tool takes no inputs.

---

## Assumptions

1. **CSV location:** The expense_claims.csv file is in `data/expense_claims.csv` relative to the project root.

2. **CSV format:** The CSV has a header row and uses standard comma separation. All rows follow the same field order.

3. **Date format:** Dates in the CSV are YYYY-MM-DD format and don't need conversion.

4. **Field completeness:** All claims have all 9 fields (claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on), though decided_by may be empty.

5. **Employee ID case:** Employee IDs are case-sensitive (E012 ≠ e012).

6. **Context availability:** The tool function receives a Context object as the second parameter (after any explicit inputs), following FastMCP's pattern.

7. **JSON serialization:** Python's json.dumps with ensure_ascii=False produces the correct JSON format, matching the search_handbook pattern.

8. **Logging setup:** The logger is already configured to write to stderr by the MCP server's logging setup.

9. **Tool registration:** Using @mcp.tool() decorator automatically registers the tool and exposes its schema to the MCP client.

10. **Sort stability:** When multiple claims have the same submitted_on date, their relative order doesn't matter for the tests.
