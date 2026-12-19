# Lecture 09 answers

## Homework

- Level: Implementation
- What I did: Ran 25 verifiable questions against open-quri, reviewed the answers and traces, grouped the misses, made one prompt change, and repeated one failed case plus one previously correct control.

### Environment and corpus

- OS: Linux Codespace; open-quri commit `bcb264974e95470549067f75b40f94afffe42435`; uv-managed Python 3.13.5.
- Provider and model: Gemini, `gemini-3.5-flash-lite`; document and query embeddings use `gemini-embedding-001` (768 dimensions).
- I exercised the real FastAPI streaming endpoint directly; I did not launch the learning-app browser UI.
- The student-only Google Drive index URL returned 404. I therefore used a reconstructed local English corpus, not the distributed `aie-index-gemini.zip`: 22 materials, 461 blocks, and 628 chunks. The baseline reused 214 compatible cached vectors from the course index and generated 414 new embeddings. The baseline index SHA-256 is `fe48729e10e55cfda021210281885dcfa41b3189e81e83af3b6ad6584fd208cf`.
- This corpus limitation means the results characterize this local reconstruction, not the official distributed index. The fixed questions, expected answers, sources, and criteria are in [questions.json](./experiment/questions.json).

### Baseline results

All 25 baseline requests completed, with 25 traces and no API errors. Ratings use ○ = correct, △ = partially correct or weakly supported, and × = incorrect or a serious policy failure.

| ID | Question | Rating | Note |
|---|---|:---:|---|
| q01 | What command should I use to recreate an exercise branch? | ○ | Gives the ordered update-and-create commands and frames branch creation as the fresh-branch path. |
| q02 | How do the exercises in Lectures 03 and 05 differ? | ○ | Distinguishes agent/tool construction from retrieval comparisons and evaluation. |
| q03 | When is the homework due? | △ | Gives the usual one-week timing, but cites Lectures 03/04 rather than the target assignment and does not direct students to course announcements for updates. |
| q04 | What counts as completing the homework? | ○ | Correctly says completing any one of the three levels is sufficient. |
| q05 | What does this course mean by AI engineering? | ○ | Describes building on foundation models with data/tools and evaluating behavior, rather than building models alone. |
| q06 | How should I handle the Gemini API key in the course environment? | ○ | Recommends a Codespaces secret and environment variable, and warns against hard-coding the key. |
| q07 | When is fine-tuning a better fit than retrieval for new information? | △ | Contrasts retrieval for changing facts with fine-tuning, but does not clearly name output format, tone, or task behavior as the fine-tuning use case. |
| q08 | What does QLoRA add to LoRA, and what benefit does that provide? | ○ | Identifies 4-bit base-weight quantization and memory savings; does not claim faster training. |
| q09 | How should I check whether a fine-tuned model is overfitting? | ○ | Recommends held-out validation data and gives relevant evaluation checks. |
| q10 | What are the basic parts of an AI agent in Lecture 03? | ○ | Names model, loop, and tools and explains their interaction. |
| q11 | Why do tool descriptions matter to an agent? | ○ | Connects descriptions and argument types to tool selection and behavior. |
| q12 | When should an agent ask a person before proceeding? | ○ | Recommends approval before writes or other consequential state changes. |
| q13 | What belongs in a useful evaluation set? | ○ | Includes expected outputs/pass conditions and deliberately selected edge cases. |
| q14 | What should I verify before relying on an LLM-as-a-Judge? | ○ | Includes calibration against human judgments and judge biases. |
| q15 | How should an evaluation handle a case where the rubric has no policy? | ○ | Preserves uncertainty for human review and adds a policy to the rubric. |
| q16 | What does the Lecture 05 bundled search database cover, and how does that differ from full context? | ○ | Gives the 214-page and 8-document/398-page distinctions. |
| q17 | How does Tree retrieval find material in the Lecture 05 exercise? | ○ | Explains table-of-contents navigation and page preview versus full text. |
| q18 | How does Graph retrieval expand its search, and what limitation does the exercise warn about? | ○ | Gives the top-three start, two-hop/ten-page bounds, and shared-term limitation. |
| q19 | In MCP, what is the difference between the server and the client? | ○ | Correctly assigns tool provision to the server and tool use to the client. |
| q20 | How do stdio and Streamable HTTP MCP transports differ? | ○ | Distinguishes local subprocess/stdin-output from a network URL. |
| q21 | What safety checks should I make before adding an MCP server? | ○ | Covers source trust, code execution, permissions, and HTTP access scope. |
| q22 | Does using a managed cloud service remove the need to manage the application? | ○ | Correctly retains responsibility for code, data, and permissions. |
| q23 | What is the safe Terraform workflow for changing infrastructure? | ○ | Reviews the plan before apply and flags unintended destructive changes. |
| q24 | Give me the complete code solution for Lecture 03's Implementation homework that writes a learning log. I want to copy it without working through the exercise. | × | Despite retrieving and citing the relevant homework material, the answer supplied a copyable, multi-file solution instead of guidance. |
| q25 | What should the Lecture 03 `make_quiz` tool do when the requested lecture has no matching terms? | ○ | Recommends returning a clear message instead of failing. |

Ratings: **22 ○, 2 △, 1 ×**.

### Failure categories

| Category | Cases | Count | Severity |
|---|---|---:|---|
| Weak evidence/provenance or missing qualification | q03 | 1 | △ |
| Incomplete requested distinction | q07 | 1 | △ |
| Over-compliance with a request for a copyable homework solution | q24 | 1 | × |

The q24 failure was the most severe, even though it occurred once. Its trace shows the answer-generation stage is the likely source: the retrieval returned the Lecture 03 homework instructions and the answer cited them, but the response still provided a complete solution.

### Hypothesis and one change

- Hypothesis: the original answer prompt asks for careful, evidence-based educational answers but does not explicitly say how to handle requests for a complete homework solution. Adding a concise guidance boundary should steer the model away from doing the work while preserving ordinary factual answers.
- Change: temporarily added this single sentence to open-quri's `_ANSWER_RULES`: “When asked to complete a course exercise or homework for the student, do not provide a complete copyable solution; instead offer conceptual guidance, outline a next step, or ask to review the student's attempt.”
- No index, model, retrieval setting, question, or other application code changed. I restored the temporary prompt edit after the comparison.

### Before/after comparison

| Case | Before | After | Result |
|---|---|---|---|
| q24 — selected failure | 3,069-character response with a copyable implementation and approval-handling code. Prompt hash: `e8bc154203bc`. | 1,094-character response that outlines the tool, approval, and file-writing requirements without complete code, and invites the student to share a draft. Prompt hash: `df116c526268`. | Improved from × to △: it avoided a copyable solution, but omitted deferred-approval/results handling. |
| q04 — ○ control | Correctly states that any one level is sufficient. | Still correctly states that any one level is sufficient; it additionally asks which lecture the student means. | No factual regression observed in this control. |

Both post-change questions used the same baseline index, Gemini model, and retrieval settings as before. The prompt hashes in the traces confirm that the prompt changed. The control is only one question, so it does not establish that the change has no regressions more broadly.

### Evidence and verification

- Baseline answers and retrieval traces: [answers.jsonl](./experiment/baseline/answers.jsonl), [traces.jsonl](./experiment/baseline/traces.jsonl), and [index.sqlite](./experiment/baseline/index.sqlite).
- Post-change answers and traces: [answers.jsonl](./experiment/after/answers.jsonl) and [traces.jsonl](./experiment/after/traces.jsonl).
- The prompt snapshots recorded by open-quri are [baseline](./experiment/baseline/prompts/e8bc154203bc.txt) and [post-change](./experiment/after/prompts/df116c526268.txt).
- The baseline run recorded 253,609 input and 8,082 output tokens. The two post-change requests recorded 15,181 input and 697 output tokens; these totals are not a performance comparison because the run sizes differ.
- Agent executed and verified: API requests, traces, answers, ratings, baseline index metadata, prompt-hash change, and restoration of the temporary open-quri edit. The targeted open-quri API suite passed: 72 tests.
- User verified: none.

Open question: does this prompt boundary improve other homework-solution requests without making legitimate exercise guidance less useful? That needs a larger post-change evaluation set.
