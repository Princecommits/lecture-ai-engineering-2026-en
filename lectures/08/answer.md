# Lecture 08 answers

## Exercise

STEP 1, STEP 2, and STEP 3 decisions: STEP 1 passed; STEP 2 failed; STEP 3 passed.

Why STEP 2 actually failed, based on the runs and traces: Removing the citation instruction changed the instructions SHA from `28311a20723b` to `189ff346c6ad`. Search still ran successfully, but all three answers omitted the required citation format. The pass rate and citation rate both fell from 1.00 to 0.00.

Notes or questions: Unit tests passed even when the live model stopped citing sources, while the regression gate caught the behavior change. One restored run initially missed a citation, but a retry passed all cases, showing that live model results can vary. Restoring the instruction returned the fingerprint to `28311a20723b`. PyPI timed out while downloading MLflow, so tracking was disabled for the local runs.

## Homework

Level completed: Implementation. Other levels attempted: Basic and Advanced.

What you did: Added `.github/workflows/gate.yml`, opened and closed trial PR #8 with the citation instruction removed, then restored it. Added the `cited_pages_retrieved` check to `app/gate.py` and tests for single citations, multiple page citations, and a cited page that was not retrieved. Submitted the homework in PR #9.

Basic result: Ran three rounds with Gemini 3.1 Flash Lite, for nine questions total. Eight passed and one answer missed its citation, giving a 0.89 pass rate and 0.89 citation rate. Requests per question averaged 2.00. Mean latency was 7.5 seconds, median was 6.6 seconds, and maximum was 15.5 seconds. The available restored default model run passed all three questions with 2.33 requests per question and 3.8 seconds mean latency. This small, nonidentical sample makes the fallback look less reliable and slower, although it used fewer requests. The local run did not record token totals or the returned model version because MLflow was unavailable.

Implementation result: All 31 tests passed. The new rule passed for retrieved page 52, failed for invented page 99, passed when both pages in a two page citation were retrieved, and failed when one cited page was missing. The full local gate then passed all three regression cases with every check passing.

Advanced result: Actions stage 0 passed. A later stage 1 run reached Gemini but returned 403 because the key's project does not have free tier API access. This is an API access limitation, not a failed citation rule. Billing is not part of the homework, so I did not enable it.

Notes or questions: The gate separates deterministic tests from live model checks. The local regression and recovery show that it catches citation failures, while the varying model output and API access restriction show why gate results need context.
