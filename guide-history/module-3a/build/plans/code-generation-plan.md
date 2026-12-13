# Code Generation Plan - Module 3a

## Implementation Steps

### Step 1: Create the empty input validation model
- [x] Add a new Pydantic BaseModel class named `GetMyExpenseClaimsInput`
- [x] Make it empty (no fields) with just `pass` in the body
- [x] Place it after `SearchHandbookInput` and before the get_my_expense_claims function

**Why:** Following the search_handbook pattern, we define an input model even though it's empty. This makes the input schema explicit (no properties) and documents our intent. The MCP library uses this model to generate the tool's inputSchema, which the test verifies is empty.

**Example:**
```python
class GetMyExpenseClaimsInput(BaseModel):
    """The checked input of get_my_expense_claims: none (the tool takes no input)."""
    pass
```

### Step 2: Define the tool function with decorator and signature
- [x] Add `@mcp.tool()` decorator
- [x] Define function: `def get_my_expense_claims(ctx: Context) -> str:`
- [x] The ONLY parameter is `ctx: Context` (no other inputs)

**Why:** The @mcp.tool() decorator registers the function as an MCP tool. Having only ctx as parameter ensures the AI model sees no inputs - it cannot specify an employee ID. The return type is str because we return JSON as text.

**Security note:** If we added a parameter like `employee_id: str`, the model would see it in the inputSchema and could write `{"employee_id": "E017"}` to access anyone's claims. Zero parameters = zero ways for the model to control whose data it sees.

### Step 3: Write the comprehensive docstring
- [x] Write a docstring explaining what the tool returns
- [x] List all 8-9 fields returned and their formats
- [x] Specify dates as YYYY-MM-DD, amounts in rupees (integers)
- [x] State clearly that the tool takes no input
- [x] Follow the same style as search_handbook's docstring

**Why:** The AI model only knows what the tool does by reading this docstring. It needs to know what fields exist, what format they're in, and that it takes no input. Clear documentation helps the model use the tool correctly in Module 3b.

**Example:**
```python
"""Get the expense claims of the employee who is asking.

Takes no input (the desk identifies who is asking). Returns a JSON list of expense claims
for the requesting employee, sorted by expense_date newest first. Each claim has:
- claim_id (string, e.g., "EXP-0031")
- employee_id (string, e.g., "E012")
- expense_date (string, YYYY-MM-DD format)
- vendor (string, vendor name)
- category (string, e.g., "meal", "local_conveyance", "client_entertainment")
- amount (integer, rupees)
- status (string, "pending" or "approved")
- decided_by (string, approver ID or empty string for pending)
- submitted_on (string, YYYY-MM-DD format)

Returns empty list [] if the employee has no claims.
"""
```

### Step 4: Get and validate the asker_id
- [x] Call `asker_id = asker_id_from(ctx)` to get who is asking
- [x] Check if `asker_id is None`
- [x] If None, raise `ValueError("No asker_id in request metadata")`
- [x] Log the call: `logger.info("get_my_expense_claims called by %s", asker_id)`

**Why:** The asker_id comes from the desk's _meta field. If it's None, something is wrong (test call without meta, or a bug). We fail fast with a clear error. The test verifies the error message contains "asker".

**How meta works:** The desk (mcp_runtime.py) calls `session.call_tool(name, arguments={}, meta={"asker_id": "E012"})`. FastMCP puts that meta into `ctx.request_context.meta`. We read it with getattr() because it's an object, not a dict.

### Step 5: Read and parse the CSV
- [x] Import csv and Path at the top if not already imported
- [x] Define the CSV path: `csv_path = Path("data/expense_claims.csv")`
- [x] Open the file: `with open(csv_path, "r", encoding="utf-8") as f:`
- [x] Create CSV DictReader: `reader = csv.DictReader(f)`
- [x] Convert to list: `all_claims = list(reader)`

**Why:** DictReader automatically parses the CSV into dicts with field names as keys. Converting to a list lets us filter and sort. We read on every call so data is current (no caching).

**CSV format:** First row is the header (claim_id,employee_id,...). Each subsequent row becomes a dict where keys are column names and values are strings.

### Step 6: Filter claims by employee_id
- [x] Filter the list: `my_claims = [c for c in all_claims if c["employee_id"] == asker_id]`

**Why:** We only want claims belonging to the requesting employee. String comparison is case-sensitive by default (E012 ≠ e012), which is what we want.

**Result:** my_claims is a list of dicts, each representing one claim. If asker_id is not in the CSV or has no claims, my_claims is an empty list.

### Step 7: Sort by expense_date, newest first
- [x] Sort in place: `my_claims.sort(key=lambda c: c["expense_date"], reverse=True)`

**Why:** `reverse=True` gives descending order (newest first). The key function extracts expense_date for comparison. YYYY-MM-DD format sorts correctly as strings (lexicographic order = chronological order for this format).

**Example:** "2026-12-02" > "2026-11-20" alphabetically, so the December claim comes first.

### Step 8: Convert amount to integer
- [x] Loop through my_claims
- [x] For each claim, convert: `claim["amount"] = int(claim["amount"])`

**Why:** CSV values are strings. We need amounts as integers so the AI model can do arithmetic. The description says "amounts in rupees" to provide the unit.

**All other fields:** Leave as strings (claim_id, dates, vendor, etc.). Dates stay YYYY-MM-DD, empty decided_by stays "".

### Step 9: Validate input and return JSON
- [x] Create the input model (even though empty): `checked = GetMyExpenseClaimsInput()`
- [x] This validates that no inputs were passed (the dict is empty)
- [x] Return JSON: `return json.dumps(my_claims, ensure_ascii=False)`

**Why:** Validating with the empty model documents that we checked the input, following the pattern. `ensure_ascii=False` allows Unicode characters in vendor names. json.dumps converts the list of dicts to a JSON string.

**Return format:** `'[{"claim_id": "EXP-0031", ...}, {"claim_id": "EXP-0027", ...}]'`

### Step 10: Verify implementation
- [x] Check that csv and Path are imported (or add imports if needed)
- [x] Ensure no print() statements (use logger only)
- [x] Verify the function has only one parameter: ctx: Context
- [x] Verify the docstring describes all fields and formats
- [x] Check that amounts are converted to int, all other fields stay as string

**Why:** These checks ensure we follow the requirements and patterns. Logging to stderr (via logger) keeps stdout clean for MCP communication.

## Implementation Notes

**Why read CSV every time:** If we cached the data in a module-level variable, the tool would miss new claims submitted while the server is running. Reading on each call ensures accuracy. The performance cost is negligible (12 rows).

**Why raise ValueError not RuntimeError:** ValueError is the standard Python exception for "wrong value" (missing required data). It's more specific than RuntimeError and conveys intent clearly.

**Why sort by expense_date not submitted_on:** Based on your answer, "newest first" means most recent expense, not most recently submitted. The test expects this ordering.

**Empty input validation:** Even though GetMyExpenseClaimsInput has no fields, we still instantiate it (`checked = GetMyExpenseClaimsInput()`) to follow the pattern and document that we validated the input.

**Field names from CSV:** The CSV columns are: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on. All 9 appear in each claim dict.

## Expected Result

After implementing these steps:
- The tool will be registered and visible in the MCP server's tool list
- E017 calling the tool gets [EXP-0033]
- E012 calling the tool gets [EXP-0031, EXP-0027] in that order
- E999 calling the tool gets []
- Calling without asker_id raises ValueError with message containing "asker"
- The inputSchema has no properties (model can't specify employee)
