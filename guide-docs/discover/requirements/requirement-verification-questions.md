# Requirement Verification Questions - Module 1

## Question 1: Retry behavior on empty responses
If Gemini returns a response with empty text but valid metadata, should we:
- **A. Accept it as a valid response** (recommended)
- B. Treat it as an error and retry
- C. Accept it but log a warning
- D. Other (please describe)

**Recommendation:** A - The docstring says return "" if there is no text. An empty answer is still a valid response from Gemini.

[Answer]: A. Accept it as a valid response — return the empty string as it is. Always read token counts from Gemini's response usage_metadata (never estimate): map prompt_token_count to input_tokens, candidates_token_count to output_tokens, and total_token_count to total_tokens.

---

## Question 2: What exceptions should trigger a retry?
When a call to Gemini fails, which exceptions should we retry?
- A. Only network errors (connection, timeout)
- **B. All exceptions from generate_content()** (recommended)
- C. Only specific Google API errors
- D. Other (please describe)

**Recommendation:** B - The test shows RuntimeError("503 The model is overloaded"), which is a generic exception. Retrying all failures is simpler and matches the test's expectations.

[Answer]: B. All exceptions from generate_content() — retry any error from the call, making at most 3 attempts in all, waiting 1 second and then 2 seconds between them (exponential backoff).

---

## Question 3: Duration measurement across retries
The function returns a duration field. Should this include:
- **A. Total time including all retry attempts** (recommended)
- B. Only the final successful call
- C. Average time per attempt
- D. Other (please describe)

**Recommendation:** A - From a service-desk perspective, the total time the user waited matters, not just the final call.

[Answer]: A. Total time including all retry attempts — measure the total time from before the first attempt, including all retries and waits, as the docstring says.

---

## Question 4: Error message detail
When all 3 attempts fail and we raise GeminiAPIError, should the message:
- A. Include the original exception details
- **B. Be a short, generic message like "Gemini API unavailable after 3 attempts"** (recommended)
- C. Include retry timing information
- D. Other (please describe)

**Recommendation:** B - The rules say "raise GeminiAPIError with a short message" and handler.py converts it to a friendly user message, so technical details aren't needed.

[Answer]: B. A short generic message such as "Failed to reach Gemini after 3 attempts" — handler.py turns GeminiAPIError into the friendly reply. Nothing logs the key or the settings.

---

## Question 5: Logging during retries
Should the function log retry attempts?
- A. Log every attempt with details
- B. Log only the final failure
- **C. No logging - let tenacity handle it** (recommended)
- D. Other (please describe)

**Recommendation:** C - The existing code has logging configured, and tenacity can handle retry logging if needed. The docstring doesn't mention logging, so keep it simple.

[Answer]: C. No extra logging — the @traceable line already traces each call, and nothing logs the key or the settings.

---

## Assumptions

1. **API key validation:** We assume the API key in `.env` is valid. If it's missing or invalid, the genai.Client or generate_content call will raise an exception, which will be retried and eventually raise GeminiAPIError.

2. **Response structure:** We assume Gemini's response always has a `text` attribute (possibly empty) and a `usage_metadata` object with the three token count fields.

3. **Model availability:** We assume MODEL_NAME ("gemini-3.5-flash-lite") is a valid model identifier that Gemini recognizes.

4. **Tenacity decorator:** We'll use `@retry` from tenacity on an inner function to keep the duration measurement accurate across retries.

5. **Thread safety:** We assume each call_gemini() invocation is independent; no shared state needs protection.
