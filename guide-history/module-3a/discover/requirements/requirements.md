# Requirements - Module 3a: The Claims Tool

## Goal
Implement a secure MCP tool that returns an employee's expense claims. The critical security requirement: the tool learns who is asking from the system (via request metadata), never from the AI model's arguments. This prevents the model from accessing other employees' private financial data, no matter how the question is phrased.

## Functional Requirements

### FR1: Return only the asker's claims
The tool returns only the expense claims of the employee identified in `ctx.request_context.meta.asker_id`. Read the asker using `asker_id_from(ctx)` or `getattr(ctx.request_context.meta, "asker_id", None)` (meta is an object, not a dictionary).

**Why:** This is the core security requirement. If employee E012 asks "What are E017's claims?", the model might try calling the tool, but it has no way to specify E017 because the tool accepts no inputs. The tool only sees that E012 is asking (from meta) and returns E012's claims.

**Test:** `test_an_employee_sees_only_their_own_claims` verifies E017 sees only EXP-0033. `test_claims_come_newest_first` verifies E012's claims are all E012's.

### FR2: Sort by expense_date, newest first
Sort the returned claims by expense_date in descending order (most recent expense first). This shows "my last claim" at the top.

**Why:** When an employee checks their claims, they want to see recent expenses first. Expense_date is when the expense occurred, which is what employees think of as "newest".

**Test:** `test_claims_come_newest_first` expects E012's claims as [EXP-0031, EXP-0027]. EXP-0031's expense_date (2026-12-02) is after EXP-0027's (2026-11-20).

### FR3: Return all claim fields
Each claim dict includes all 9 CSV columns: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on. Empty fields (like decided_by for pending claims) return empty string "".

**Why:** Consistent structure helps the AI model reason about the data. Keeping all fields means the model doesn't need special logic for missing fields.

**Test:** `test_each_claim_has_the_described_fields` verifies all 8 fields are present (note: it checks 8, not 9, so verify the actual count).

### FR4: Return amounts as integers
The amount field is an integer (650, 4200), not a string with currency. The tool's description states "amounts in rupees" to clarify the unit.

**Why:** The AI model can do arithmetic (sum claims, check against limits, compare amounts) only with numeric values. The description provides the unit context.

**Test:** Data verification after parsing CSV.

### FR5: Keep date format YYYY-MM-DD
Dates (expense_date, submitted_on) stay in YYYY-MM-DD format as in the CSV.

**Why:** This format is unambiguous, sortable, and matches ISO 8601. The tool description documents this format for the model.

**Test:** `test_each_claim_has_the_described_fields` checks expense_date == "2026-12-07".

### FR6: Read CSV on every call
Load data/expense_claims.csv fresh on each tool call, so data is always current.

**Why:** If claims are submitted while the server is running, the tool should see them. Reading on each call ensures accuracy without server restarts.

**Test:** Implicit - tests pass without caching.

### FR7: Return empty list for unknown employee
If the employee_id doesn't exist in the CSV or has no claims, return an empty list [].

**Why:** An employee with no claims is valid (they haven't submitted any yet). Empty list is the natural "no results" response.

**Test:** `test_an_unknown_employee_gets_no_claims` verifies E999 returns [].

### FR8: Accept zero inputs
The tool function has only one parameter: `ctx: Context`. No explicit input parameters. The input validation model is an empty Pydantic BaseModel with no fields.

**Why:** If the tool accepted an employee_id parameter, the AI model could specify any ID and try to access any employee's claims. Zero inputs + meta-based identification = security.

**Test:** `test_the_tool_takes_no_inputs` verifies inputSchema has no properties.

### FR9: Fail when asker_id is missing
If `ctx.request_context.meta` has no `asker_id`, raise ValueError with a message containing the word "asker" (e.g., "No asker_id in request metadata").

**Why:** Every legitimate call from the desk includes asker_id. If it's missing, something is wrong (test call without meta, or a bug). Failing fast with a clear error is better than returning empty results.

**Test:** `test_a_call_with_no_asker_is_refused` verifies the tool fails and the error message contains "asker".

### FR10: Describe the tool for the AI model
The tool's docstring explains what it returns (list of expense claims), each field and its format (dates as YYYY-MM-DD, amounts in rupees), and that it takes no input.

**Why:** The AI model only knows what the tool does by reading this description. A clear description helps the model decide when to call the tool and how to interpret the results.

**Test:** Integration test - the model will use this tool correctly in Module 3b.

## Guardrails

### G1: No employee ID in arguments
The tool must have zero input parameters (only ctx: Context). The AI model must have no way to specify an employee ID.

**Enforcement:** Empty Pydantic model for input validation. Test verifies inputSchema has no properties.

### G2: Asker ID from system only
The asker's employee ID comes from `ctx.request_context.meta.asker_id`, which the desk (mcp_runtime.py) sets. The model never sees or controls this value.

**Enforcement:** Read meta with `getattr(ctx.request_context.meta, "asker_id", None)`. Raise error if None.

### G3: Log to stderr only
Use `logger.info()` or `logger.error()` for logging, never `print()`. The MCP server uses stdout for client communication, so printing breaks the connection.

**Enforcement:** Use the existing `logger` object. No print statements in the tool code.

### G4: Filter by employee_id exactly
When filtering claims, match employee_id exactly (case-sensitive). E012 ≠ e012.

**Enforcement:** Python's standard string comparison is case-sensitive by default.

### G5: Handle CSV errors gracefully
If data/expense_claims.csv is missing or malformed, let the exception propagate with a clear error. Don't return empty list or hide the problem.

**Enforcement:** No try-except around CSV reading. File errors should be visible during development and deployment.

## Success Criteria

1. **Unit tests pass:** `uv run pytest tests/test_module3a.py` shows all tests passed.

2. **E017 sees only EXP-0033:** `uv run tools_check.py --as E017` lists EXP-0033 and no other employee's claims.

3. **E012 sees only E012's claims:** `uv run tools_check.py --as E012` lists EXP-0031 and EXP-0027, in that order (newest first).

4. **Full system check:** `uv run check.py` reports PASS for all checks.
