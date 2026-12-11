# Lecture 08 answers

## Exercise

STEP 1, STEP 2, and STEP 3 decisions: STEP 1 passed; STEP 2 failed; STEP 3 passed.

Why STEP 2 failed, based on the runs and traces: Removing the citation instruction changed the instructions SHA from `28311a20723b` to `189ff346c6ad`. Search still ran successfully, but all three answers omitted the required citation format. The pass rate and citation rate both fell from 1.00 to 0.00.

Notes or questions: Unit tests passed even when the live model stopped citing sources, while the regression gate caught the behavior change. One restored run initially missed a citation, but a retry passed all cases, showing that live model results can vary. Restoring the instruction returned the fingerprint to `28311a20723b`. PyPI timed out while downloading MLflow, so tracking was disabled for the local runs.

## Homework

Level: Advanced

What you did: Added `.github/workflows/gate.yml`, opened and closed trial PR #8 with the citation instruction removed, then restored it. Submitted the homework in PR #9.

Results: Locally, removing the instruction failed all three regression cases, with a 0.00 pass rate. Restoring it passed all three, with a 1.00 pass rate. Actions stage 0 passed all 30 tests. Earlier Actions runs skipped stage 1 because no key was configured. A later run reached stage 1, but Gemini returned 403 because the key's project does not have free tier API access.

Notes or questions: The Actions failure is an API access limitation, not a failing citation rule. Billing is not part of the homework, so I did not enable it. The gate separates deterministic tests from live model checks, and the results show why both are useful.
