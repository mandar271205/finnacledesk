# Requirements - Module 1: Gemini API Call

## Goal
Implement `call_gemini(message_text, system_instruction)` to send questions to Gemini and return answers with accurate token counts for cost tracking. The function must handle API failures gracefully by retrying up to 3 times before giving up.

## Functional Requirements

### FR1: Call Gemini with message and system instruction
Create a Gemini client using the API key from the GEMINI_API_KEY environment variable and call `generate_content()` with the specified model, message text, and system instruction.

**Test:** `test_it_sends_the_question_and_the_instruction` verifies the correct model name, message content, and system instruction are passed to Gemini.

### FR2: Return the answer text
Extract the text from Gemini's response and return it in the "reply" field. If the response has no text, return an empty string.

**Test:** `test_it_returns_the_answer` checks that the reply field contains Gemini's response text.

### FR3: Return real token counts
Read the token counts from the response's `usage_metadata` field (prompt_token_count, candidates_token_count, total_token_count) and map them to input_tokens, output_tokens, and total_tokens in the returned dictionary. Never estimate or invent these numbers—LangSmith uses them to calculate costs.

**Test:** `test_it_returns_the_real_token_counts` verifies the exact counts match what Gemini's usage_metadata reports.

### FR4: Retry failed calls with exponential backoff
If `generate_content()` raises any exception, retry the call. Make at most 3 attempts in all, waiting 1 second before the second attempt and 2 seconds before the third (exponential backoff: multiplier=1, min=1, max=4).

**Test:** `test_a_failure_is_retried` confirms a single failure is retried and succeeds on the second attempt.

### FR5: Raise GeminiAPIError after 3 failed attempts
If all 3 attempts fail, raise `GeminiAPIError` with a short message like "Failed to reach Gemini after 3 attempts". The handler will convert this into a friendly user message.

**Test:** `test_it_gives_up_after_three_attempts` verifies exactly 3 attempts are made before raising GeminiAPIError.

### FR6: Measure total duration
Measure the total time from the start of the first attempt to the completion of the successful attempt (or final failure), including all retry waits. Return this in the "duration" field as seconds (float).

**Test:** `test_it_reports_how_long_the_call_took` checks that duration is a non-negative number.

## Guardrails

### G1: API key security
The API key is read from `.env` via `os.getenv("GEMINI_API_KEY")` and never printed, logged, or written to any file. The existing `load_dotenv()` call loads it; the implementation only uses it.

**Enforcement:** Use `os.getenv()` to access the key. No print, log, or file write statements mention the key. The finish checklist includes a grep check on staged files to ensure no keys are committed.

### G2: Preserve tracing configuration
The `@traceable` decorator above `call_gemini()` must remain unchanged. It sends each call to LangSmith with the model name, tokens, and cost calculated from usage_metadata.

**Enforcement:** Only modify the function body. The @traceable line, imports, MODEL_NAME, and GeminiAPIError definition are given and must not change.

### G3: Use specified libraries and versions
Use `google.genai.Client`, `google.genai.types.GenerateContentConfig`, and `tenacity.retry` with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`. Library versions in pyproject.toml stay as specified.

**Enforcement:** Follow the exact API calls from the rules. If a library version seems wrong, check PyPI before changing it.

## Success Criteria

1. **Unit tests pass:** `uv run pytest tests/test_module1.py` shows all tests passed (live test skipped without RUN_LIVE=1).

2. **CLI tool works:** `uv run ask.py "What is FinnacleDesk?" --as E012` prints a JSON response with a reply and usage showing input_tokens, output_tokens, and total_tokens all greater than zero.

3. **Full system check:** `uv run check.py` reports PASS for all 7 checks, including the Gemini API test and the chat endpoint test.
