# Execution Plan - Module 1

## Files to Change

### 1. `gemini_client.py`
**What:** Fill in the body of `call_gemini(message_text, system_instruction)`.

**Why:** This is the only application code that changes in Module 1. The function currently raises NotImplementedError; we'll replace that with the working implementation.

**Changes:**
- Create a Gemini client with the API key from environment
- Define an inner function decorated with `@retry` to handle the API call with exponential backoff
- Call `generate_content()` with the model name, message, and system instruction
- Extract the reply text (or empty string) and usage metadata
- Measure total duration across all attempts
- Return a dict with reply, usage_metadata, and duration
- Raise GeminiAPIError if all 3 attempts fail

**What stays:** Imports, MODEL_NAME, GeminiAPIError class, @traceable decorator, and the function signature.

## Tests to Write

No new test files. The existing `tests/test_module1.py` is locked and contains all required tests:
- `test_it_returns_the_answer` - verifies reply extraction
- `test_it_returns_the_real_token_counts` - verifies token mapping
- `test_it_sends_the_question_and_the_instruction` - verifies API call parameters
- `test_it_reports_how_long_the_call_took` - verifies duration measurement
- `test_a_failure_is_retried` - verifies retry on failure
- `test_it_gives_up_after_three_attempts` - verifies 3-attempt limit
- `test_live_gemini_answers` - optional live test with real API

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module1.py` - all tests pass (live test skipped)
2. **CLI test:** `uv run ask.py "What is FinnacleDesk?" --as E012` - prints reply with real token counts
3. **System check:** `uv run check.py` - all 7 checks pass

## What We Will Not Do

- **No changes to given files:** main.py, handler.py, ask.py, check.py, ui/, tests/test_module1.py remain unchanged
- **No new dependencies:** Use only the libraries already in pyproject.toml
- **No logging additions:** The @traceable decorator handles tracing; no extra logging needed
- **No configuration changes:** .env stays as-is; we only read from it
- **No optimization:** Keep the implementation straightforward; retrying 3 times with exponential backoff is sufficient
- **No error handling beyond retries:** Let exceptions bubble up naturally; tenacity and GeminiAPIError handle failures

## Work Estimation

This is one unit of work:
- Implement the function body (~30 lines)
- Run tests and verify success
- Run check.py to validate the full system

Estimated completion: Single iteration with test verification.
