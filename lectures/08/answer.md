# Lecture 08 answers

## Exercise

<!-- Leave incomplete steps blank. -->

- STEP 1–3 decisions (pass / fail): STEP 1 passed; STEP 2 failed; STEP 3 passed.
- Why STEP 2 failed, based on the runs and traces: Removing the citation instruction caused the instructions SHA to change from `28311a20723b` to `189ff346c6ad`. Search still ran successfully, but all three answers omitted the required citation format, so `pass_rate` and `citation_rate` both dropped from 1.00 to 0.00.
- Notes or questions: The unit tests passed even when the live model stopped citing sources; the regression gate caught the behavior change. One initial restored run also missed a citation, while a retry passed all cases, showing that live-model results can vary. Restoring the instruction returned the fingerprint to `28311a20723b`. PyPI timed out while downloading MLflow, so the local runs used `--no-record`.

## Homework

<!-- Complete one level. -->

- Level (Basic / Implementation / Advanced): Advanced
- What you did: Added `.github/workflows/gate.yml`, opened and closed trial PR #8 with the citation instruction removed, then restored it. Submitted the homework in PR #9.
- Results: Locally, removing the instruction failed all 3 regression cases (0.00 pass rate); restoring it passed all 3 (1.00). Actions stage 0 passed all 30 tests. Its first runs skipped stage 1 without a key; a later run reached stage 1 but Gemini returned 403 because the key's project does not have free-tier API access.
- Notes or questions: The Actions failure is an API-access limitation, not a failing citation rule. Billing is not part of the homework, so I did not enable it. The gate separates deterministic tests from live-model checks, and its results show why both are useful.
