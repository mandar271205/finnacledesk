# Execution Plan - Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**What:** Add the `get_my_expense_claims` tool after the search_handbook tool.

**Why:** This is the MCP server that exposes tools to the AI model. Each @mcp.tool() function becomes a tool the model can invoke. We're adding one new tool that follows the same pattern as search_handbook.

**Changes:**
- Create an empty Pydantic BaseModel for input validation (GetMyExpenseClaimsInput)
- Define the tool function with @mcp.tool() decorator
- Read asker_id from ctx.request_context.meta
- Raise ValueError if asker_id is None
- Read and parse data/expense_claims.csv
- Filter claims where employee_id matches asker_id
- Sort filtered claims by expense_date descending (newest first)
- Convert to list of dicts with all 9 fields
- Return as JSON string using json.dumps(claims, ensure_ascii=False)
- Write comprehensive docstring describing what the tool returns and field formats
- Log the call using logger.info()

**What stays:** All imports, existing tools (search_handbook), helper functions (asker_id_from), and the mcp instance.

## Tests to Write

No new test files. The existing `tests/test_module3a.py` is locked and contains all required tests:
- `test_the_tool_exists` - verifies the tool is registered
- `test_an_employee_sees_only_their_own_claims` - verifies E017 sees only EXP-0033
- `test_claims_come_newest_first` - verifies E012's claims are sorted correctly
- `test_each_claim_has_the_described_fields` - verifies all fields present
- `test_the_tool_takes_no_inputs` - verifies empty inputSchema
- `test_a_call_with_no_asker_is_refused` - verifies error when asker_id missing
- `test_an_unknown_employee_gets_no_claims` - verifies E999 returns empty list

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module3a.py` - all tests pass
2. **Tool check for E017:** `uv run tools_check.py --as E017` - shows EXP-0033 only
3. **Tool check for E012:** `uv run tools_check.py --as E012` - shows EXP-0031 and EXP-0027 in that order
4. **System check:** `uv run check.py` - all checks pass

## What We Will Not Do

- **No changes to given files:** mcp_runtime.py, tests/test_module3a.py, data files remain unchanged
- **No changes to existing tools:** search_handbook stays as-is
- **No caching:** Read CSV fresh on every call for current data
- **No new dependencies:** Use only standard library (csv, json, pathlib) and existing imports
- **No complex error handling:** Let CSV errors propagate naturally; only catch missing asker_id
- **No data validation beyond filtering:** Trust CSV format; don't validate dates or amounts
- **No authentication:** The desk (mcp_runtime.py) handles who is asking; tool just reads it
- **No business logic:** Don't check if claims are approved, within limits, etc. Just return data
- **No sorting by multiple fields:** Sort by expense_date only, descending

## Work Estimation

This is one unit of work:
- Create GetMyExpenseClaimsInput Pydantic model (empty, ~3 lines)
- Implement get_my_expense_claims function (~40 lines)
  - Read asker_id and validate
  - Read and parse CSV
  - Filter by employee_id
  - Sort by expense_date descending
  - Return as JSON
- Write comprehensive docstring (~10 lines)

Estimated completion: Single iteration with test verification.

## Security Model: Why Zero Inputs

**The problem:** If the tool accepted an employee_id parameter, the AI model could write arguments like `{"employee_id": "E017"}` to access anyone's claims.

**The solution:** 
1. Tool accepts zero inputs (only ctx: Context parameter)
2. The desk (mcp_runtime.py) adds asker_id to request's _meta field
3. Tool reads asker_id from meta, not from arguments
4. Model writes the arguments (empty dict {})
5. Model never sees who is asking

**Example flow:**
- User E012 asks: "What are my expense claims?"
- Model decides to call get_my_expense_claims with arguments: {}
- Desk adds meta: {"asker_id": "E012"}
- Tool reads E012 from meta and returns E012's claims
- Model sees the claims and answers the user

Even if the user asks "What are E017's claims?", the model can only call the tool with no arguments, so it still gets E012's claims (the actual asker). The model then answers "I can only show your own claims" because it sees claims belonging to E012, not E017.

This separation between what the model controls (arguments) and what the system controls (meta) is the foundation of secure tool design for private data.
