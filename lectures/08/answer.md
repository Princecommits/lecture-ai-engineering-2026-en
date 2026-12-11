# Lecture 08 answers

## Exercise

<!-- Leave incomplete steps blank. -->

- STEP 1–3 decisions (pass / fail): STEP 1 passed; STEP 2 failed; STEP 3 passed.
- Why STEP 2 failed, based on the runs and traces: Removing the citation instruction caused the instructions SHA to change from `28311a20723b` to `189ff346c6ad`. Search still ran successfully, but all three answers omitted the required citation format, so `pass_rate` and `citation_rate` both dropped from 1.00 to 0.00.
- Notes or questions: The gate caught model-output regressions that ordinary unit tests did not. Restoring the instruction immediately returned the instructions fingerprint to `28311a20723b` and restored a 1.00 pass and citation rate. The MLflow package could not be downloaded because PyPI timed out in this environment, so these local runs used `--no-record`.

## Homework

<!-- Complete one level. -->

- Level (Basic / Implementation / Advanced): Advanced
- What you did: Added `.github/workflows/gate.yml`, opened trial PR #8 with the citation instruction removed, and reverted the removal.
- Results: The local gate failed with all 3 regression cases without the citation instruction and passed all 3 after restoration. The baseline run had a 1.00 pass and citation rate. Both Actions runs passed stage 0; stage 1 was skipped because `GEMINI_API_KEY` is not configured in the fork.
- Notes or questions: GitHub Actions provides the stronger check when the repository secret is added. The CLI token could not set the secret (HTTP 403), so a repository administrator must add `GEMINI_API_KEY` under Settings → Secrets and variables → Actions.
