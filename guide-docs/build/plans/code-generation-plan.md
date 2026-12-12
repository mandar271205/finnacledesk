# Code Generation Plan - Module 1

## Implementation Steps

### Step 1: Set up duration tracking
- [x] Record the start time using `time.time()` before any attempts
- [x] This timestamp will be used to calculate total duration including all retries

**Why:** We need to measure the total time the user waits, not just the final successful call.

### Step 2: Define the retry-wrapped inner function
- [x] Create an inner function `_call_with_retry()` that makes the actual API call
- [x] Decorate it with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4), reraise=True)`
- [x] Inside this function, create the Gemini client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Call `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`
- [x] Return the response object

**Why:** Tenacity's `@retry` decorator handles the retry logic cleanly. Using an inner function keeps the duration measurement accurate by timing the outer function. The `reraise=True` ensures the final exception reaches our exception handler.

### Step 3: Call the retry-wrapped function and handle failures
- [x] Wrap the call to `_call_with_retry()` in a try-except block
- [x] In the try block, call `response = _call_with_retry()`
- [x] In the except block, catch all exceptions and raise `GeminiAPIError("Failed to reach Gemini after 3 attempts")`

**Why:** After 3 failed attempts, tenacity will raise the last exception. We catch it and convert it to GeminiAPIError as the requirements specify.

### Step 4: Extract reply text
- [x] Get the reply text: `reply = response.text if hasattr(response, 'text') else ""`
- [x] Handle the case where response.text might be None by using `reply = response.text or ""`

**Why:** The docstring says return "" if there is no text. This handles both missing and empty text attributes.

### Step 5: Extract and map token counts
- [x] Get the usage metadata: `usage = response.usage_metadata`
- [x] Create the usage_metadata dict mapping:
  - `"input_tokens": usage.prompt_token_count`
  - `"output_tokens": usage.candidates_token_count`
  - `"total_tokens": usage.total_token_count`

**Why:** LangSmith reads these exact field names from the returned dict. The @traceable decorator passes them to LangSmith for cost calculation.

### Step 6: Calculate duration and return result
- [x] Calculate duration: `duration = time.time() - start_time`
- [x] Return the dict with three keys: `{"reply": reply, "usage_metadata": {...}, "duration": duration}`

**Why:** The handler expects exactly these three fields. Duration shows how long the user waited, including retries.

### Step 7: Verify the implementation
- [x] Remove the `raise NotImplementedError(...)` line that's currently in the function body
- [x] Ensure no code prints, logs, or writes the API key
- [x] Ensure the @traceable decorator line above the function is unchanged
- [x] Ensure imports, MODEL_NAME, and GeminiAPIError definition are unchanged

**Why:** These are the guardrails from the requirements. The given parts must stay as-is.

## Implementation Notes

**Client creation:** The Gemini client is created inside the retry-wrapped function, so each retry gets a fresh client. This avoids potential issues with connection state.

**Error handling:** We catch all exceptions from generate_content() and retry them, as confirmed in the requirement verification. After 3 attempts, tenacity re-raises the exception, which we catch and convert to GeminiAPIError.

**Token count mapping:** The test verifies exact field names (input_tokens, output_tokens, total_tokens), so the mapping must be precise.

**Empty responses:** If Gemini returns empty text, we return "" as the reply but still return the real token counts. This is a valid response.

## Expected Result

After implementing these steps, `call_gemini()` will:
- Accept a message and system instruction
- Retry up to 3 times with exponential backoff (1s, 2s waits)
- Return Gemini's answer with accurate token counts
- Raise GeminiAPIError if all attempts fail
- Measure total duration including retries
