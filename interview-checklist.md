# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. The app has four main layers: the browser chat page in ui/, the FastAPI server in main.py, handle() in handler.py, and the LangGraph agent in agent.py talking to MCP tools over mcp_runtime.py. Guard checks in guard.py, claim rules in claim_rules.py, signed links in links.py, and replay evals in .github/workflows/evals.yml keep the risky parts in code instead of relying on prompts. I kept it to just these pieces without conversation memory or a YAML allow-list yet because those belong in the full build.
2. In build_index.py, split_into_rules() splits the handbook into 12 rules, search() pulls the top 5 matches, and found_rule_ids() drops any made-up rule IDs in plain Python ("What is my meal limit?" cited FIN-001 with 0.71 while leaving out HR-017, and FIN-099 showed zero citations). In Module 6, evals/scenarios.yaml runs 14 end-to-end cases in MODEL_MODE=replay on every push, hitting 14 of 14 passed with a 0% hallucination rate across all 5 answer cases.
3. In Module 3a, get_my_expense_claims in finnacle_mcp_server/server.py takes zero input fields (GetMyExpenseClaimsInput), reading asker_id only from _meta so the model can't ask for someone else's data. In Module 3b, guard.py stops any message naming another staff ID (like "E012" or "e012") before any AI or tool call runs, and agent.py caps the loop at MAX_AI_CALLS = 4. In Module 4, Gemini only reads the receipt while decide_claim() in claim_rules.py decides in Python (in labs/four_ways.py on RC-10.png, the ReAct agent fell for "Pay now", but Way 4 sent it to manager_review). In Module 5, only the human manager can approve or reject those waiting claims through HMAC-signed links in links.py, and record_decision() makes sure only the first click counts.
4. In gemini_client.py, call_gemini() uses tenacity to retry up to 3 times if the Gemini call fails, waiting 1 second and then 2 seconds before giving up. After the third failure it raises GeminiAPIError, and handler.py catches that to show a normal apology message instead of crashing. Since my timer starts before the first try, duration counts those retry waits too.
5. Only the user's question text and the short SYSTEM_INSTRUCTION in handler.py go to Gemini, and all staff and claim info in data/employees.csv (10 employees) and data/expense_claims.csv is fake test data. The asker ID is never taken from the chat text; mcp_runtime.py passes it in _meta, and my Gemini and LangSmith keys stay inside .env (confirmed ignored by git check-ignore .env).
6. In handbook_search.py, search() matches question embeddings against 12 rule vectors in Chroma using cosine similarity (top 5), and found_rule_ids() uses a Python set for one-step lookup. In Module 4, claim_decision.py reads limits from data/rule_card.csv, and decide_claim() builds a Python set of normalized (vendor, date) pairs once from earlier_claims so every duplicate check is one lookup. In Module 5, links.py enforces a claim state machine using an HMAC-SHA256 signature (checked with hmac.compare_digest using the key in data/approval.key) plus a single guarded SQL UPDATE (WHERE claim_id = ? AND status = 'manager_review'), where rowcount == 1 decides the first click and a second click on EXP-0035 printed "Decision already recorded".
7. I read prompt_token_count, candidates_token_count, and total_token_count straight from Gemini's usage_metadata instead of guessing, and @traceable logs them to LangSmith for cost. In Module 1, a plain reply took 81 tokens (44 input, 37 output) in 1.34 seconds, while Module 3b's claim check needed 2 AI calls plus 1 tool call (1184 total tokens in 8.67 seconds). Across all 14 cases in my Module 6 eval report (evals/test_evals.py), the full suite used 16 AI calls (16752 input and 1598 output tokens, estimated $0.0090 at paid rates) with a median recorded live latency of 3.73 s over the 12 Gemini-calling cases.
8. Across Modules 1 to 6 (tagged module-1 through module-6 with stage notes saved in guide-history/), the UI, server, handler.py, MCP wiring, receipt reader, and eval runner were given, and I built call_gemini(), the handbook RAG functions, get_my_expense_claims, guard.py + agent.py, decide_claim(), links.py, and the final two eval scenarios. Early on when Kiro asked about retry logging and sorting claims by submitted_on, I pushed back so we kept @traceable clean without extra logs and sorted claims by expense_date instead.
