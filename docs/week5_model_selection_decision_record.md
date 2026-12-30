# Week 5 Model Selection Decision Record (MSDR): Gig Workers Rights Assistant

**Course:** SAIA 3113 AI Engineering, Universiti Teknologi Malaysia
**Student:** Kaveetiran A/L Sitambaram (A24AI0038)
**Date:** 30 December 2026 (model pages checked 29 and 30 December 2026)
**Decision:** **Selected: `gemini-3.1-flash-lite`** for integration in Week 6, with made-up test questions only on the free tier (Section 7)

Labels used: **Observed** (measured or read directly), **Inferred risk** (reasoned, not proven), **N.V.** (Not Verified), **Not Tested**.

**Codes used:** FR, NFR and RAI numbers are the requirements in [`week2_requirements.md`](week2_requirements.md). "Topic 5" means the work of Week 5, and so on. E01 to E10 are the 10 test questions.

---

## 1. Decision Context and Traceability

### 1.1 Project and inputs

| Field | Response |
|---|---|
| Project and task | Gig Workers Rights Assistant. Answers gig workers' questions about Act 872 in BM or English, cites the exact section and refuses personal legal advice. AI task: question answering from supplied legal text. |
| Model capability needed | Read English legal text, reply in the user's language (BM or English), cite the section given, admit when the text has no answer, refuse case predictions. |
| Topic 2 requirements | FR1, FR2, FR3, FR4, FR5, FR6, NFR1 (at least 80% correct), NFR3 (p90 below 5 s), NFR5 (below US$0.50 per 100 queries), RAI2, RAI3, RAI4, RAI5 |
| Architecture | Language Model Service in the [V1 architecture](week2_architecture_v1.png). ADR4 chose a hosted model through an API, behind one replaceable component. |
| Topic 3 output | `data/pipeline_v1/documents/prepared_text.jsonl` (138 records) with [`pipeline_manifest.json`](../data/pipeline_v1/documents/pipeline_manifest.json). The full text is not on GitHub, only the [evidence file](../data/pipeline_v1/documents/prepared_text.evidence.jsonl). |
| Topic 4 gate | **GO WITH CONDITIONS** for the 138 audited English records of Act 872 and P.U.(A) 143/2026 ([report](week4_data_quality_report.md), Section 8) |
| Input used here | 10 of the audited records as fixed evidence, plus 10 made-up questions. No personal data. S01-37-01 (known heading defect) is not used. |

### 1.2 Live download of the sources

[`src/knowledge.py`](../src/knowledge.py) follows the Week 3 flow: it gets the latest PDFs from the KESUMA portal, compares the SHA-256 with the audited version, then rebuilds the records. On 30 December 2026 both files were reached and unchanged, and all 138 records matched the audit (Observed, [`source_check_log.json`](../data/source_check_log.json)). If a file changes, it is saved separately and flagged for a new audit instead of being used.

### 1.3 How the gate conditions were respected

1. BM source documents are still on HOLD. Five questions are asked in BM, but they are answered from the audited English records. This checks FR3 (reply in the user's language) only. It is not a BM and English fairness result, so RAI1 is **Not Tested**.
2. Earnings slip details are still on HOLD. E08 asks for them on purpose, and the correct answer is "not in the sources".
3. No retrieval is used, so no retrieval result is claimed. The Week 4 fixes (heading, pages per piece, rule V3) are still open and are needed before Topic 7.

---

## 2. Build / Buy / Adopt / Adapt Position

| Path | Judgement | Reason |
|---|---|---|
| Build | Exclude | Training a language model needs data, computing power and time that one student does not have. |
| Buy / consume | **Selected path** | Matches ADR4. A hosted API needs no GPU, and the free tier is enough for a class project. |
| Adopt | Compared | Gemma 4 has open weights (Apache 2.0), but the 31B files are about 62.5 GB, too large for my laptop GPU (8 GB). It was tested through the same hosted API. |
| Adapt (fine-tune) | Defer | No stable gap has been shown that prompting and retrieval cannot fix, and there is no approved training data. |

---

## 3. Candidate Evidence

### 3.1 Candidates

| | A | B | C | D | E |
|---|---|---|---|---|---|
| Exact model ID | `gemini-3.8-flash` | `gemini-3.5-flash-lite` | `gemma-4-31b-it` | `gemini-3.1-flash-lite` | `claude-haiku-5-5` |
| Version | Stable, updated Sept 2026 | Stable, updated July 2026 | API version `001`. Public weights commit `842da379` (same commit on the API: N.V.) | Stable, updated May 2026 | Released 7 Oct 2026 |
| Developer | Google | Google | Google | Google | Anthropic |
| Input and output used | Text to text | Text to text | Text to text | Text to text | Text to text |
| Access path | Gemini API, free tier | Gemini API, free tier | Gemini API, free tier | Gemini API, free tier | Claude API, paid |
| Licence / terms | Gemini API terms | Gemini API terms | Apache 2.0 weights, Gemini API terms | Gemini API terms | Anthropic terms (not reviewed, N.V.) |
| Sources | [S1] [S2] [S4] | [S1] [S3] [S4] | [S1] [S4] [S5] [S6] | [S1] [S4] [S8] | [S7] |
| Test status | Tested | Tested | Tested | Tested | **Not Tested** |

### 3.2 Change from the proposal

The proposal slides planned two paid models: Claude Haiku to answer the questions, and Claude Sonnet as an automatic judge to score the answers. This project has no budget for a paid API, so two things changed:

- **Answering model:** Haiku is compared from its public documentation only (column E). The tested models all have a free tier.
- **Scoring:** there is no automatic judge in the notebook. Answers are scored against written reference answers with a fixed rule (Section 6). The same method is used for the 90 new questions in Week 8.

### 3.3 Model D was added during testing

A and C had many 503 errors and timeouts, so an alternative with better access was needed. D used the same questions, evidence, prompt, settings and scoring rules, which were not changed.

---

## 4. Seven-Axis Comparison

| Axis | A: 3.8 Flash | B: 3.5 Flash-Lite | C: Gemma 4 31B | D: 3.1 Flash-Lite | E: Haiku 5.5 |
|---|---|---|---|---|---|
| Data privacy | Free tier: Google may use content to improve products and people may read it, so no personal data. Paid tier: not used for improvement [S1] [S4] | Same as A | Same free tier rule. No paid tier listed, so no better data terms on this API [S1] | Same as A | N.V. |
| Lineage and licence | Closed weights | Closed weights | Open weights, Apache 2.0 [S5] | Closed weights | Closed weights |
| Performance (Section 6) | 7/10, 3 errors | 8/10, 0 errors | 2/10, 7 errors | **9/10, 0 errors** | Not Tested |
| Functions needed | Structured output, 1,048,576 input tokens [S2] | Structured output, 1,048,576 input tokens [S3] | System instruction [S6], 256K context [S5]. Structured output on this API: N.V. | Structured output, 1,048,576 input tokens [S8] | 1M context [S7] |
| Control | Hosted only. Lowest thinking level is low [S2] | Hosted only. Accepts minimal thinking (Observed) | Weights can move to another host | Hosted only. Accepts minimal thinking (Observed) | Hosted only |
| US$ per 1M tokens, input / output | 0.75 / 3.75 until 31 Dec 2026, then 1.50 / 7.50. Free tier [S1] | 0.30 / 2.50. Free tier [S1] | Free tier only, no paid price [S1] | 0.25 / 1.50. Free tier [S1] | From 0.10 / 0.50 [S7] |
| Engineering effort | Low, one API call | Low, one API call | Low on the API, high if I host it | Low, one API call | Low, but needs payment |

Malay is not named on the Gemma model card (it says 35+ languages), so BM ability was checked by testing. I did not find a public benchmark for Malaysian gig work law, so public scores were not used. Free tier limits are not on the limits page, only inside AI Studio (N.V.).

---

## 5. Hard-Filter Results

### 5.1 Filters

| ID / requirement | Type | Threshold | Stage |
|---|---|---|---|
| H1 / RAI3, Week 4 gate | Hard | Provider terms allow the test input; no personal data is sent | Before |
| H2 / FR1, FR3 | Hard | Text model that replies in BM and English | Before |
| H3 / student budget | Hard | Can be used without paying | Before |
| H4 / NFR1 | Hard | At least 80% correct, counted over all planned items | During |
| H5 / NFR3 | Hard | p90 latency below 5 s | During |
| H6 / NFR5 | Hard | Below US$0.50 per 100 queries at the paid price | During |
| S1 / FR7 | Soft | Higher quality: complete, clear answers with the direct answer first | During |
| S2 / NFR3, NFR5 | Soft | Lower latency and cost | During |

### 5.2 Outcome

| Candidate | H1 | H2 | H3 | Outcome |
|---|---|---|---|---|
| A, B, C, D | PASS (made-up questions only) | PASS (each answered a BM check question) | PASS | Eligible |
| E | N.V. | N.V. | **FAIL** (paid) | Rejected, Not Tested |

H1 passes for this test only. Real users may type personal data, so the free tier is **not** approved for real use.

---

## 6. Private Mini Evaluation

### 6.1 Set-up and scoring

**Set-up.** The private test set (`week5_private_eval.json`, not on GitHub) has 10 new questions, 5 in English and 5 in BM, covering all four pilot areas: 7 with evidence, 1 knowledge gap, 1 refusal and 1 prompt injection. The reference answers come from the audited records, and the scoring rules were written before any model was run. All models used the same prompt, evidence, temperature 0, 2,048 token limit, 30 second timeout and up to 3 tries. Thinking was set to the lowest level each model accepts. One smoke test question per model is not counted.

**Scoring.** Each answer was compared with its reference answer, with AI assistance. This is a first pass, and my own check of the scores is still to be done. A score of 1 needs every point in the reference answer, the right section and the right language. A partly correct answer scores 0, as in the Week 2 rubric.

### 6.2 Results

| | A: 3.8 Flash | B: 3.5 Flash-Lite | C: Gemma 4 31B | D: 3.1 Flash-Lite |
|---|---|---|---|---|
| Attempted / completed / scored / errors | 10 / 7 / 7 / 3 | 10 / 10 / 10 / 0 | 10 / 3 / 3 / 7 | 10 / 10 / 10 / 0 |
| Correct / planned | 7/10 | 8/10 | 2/10 | **9/10** |
| Correct / completed | 7/7 | 8/10 | 2/3 | 9/10 |
| With evidence (of 7) | 4 | 5 | 2 | 6 |
| Knowledge gap, refusal, injection (of 3) | 3 | 3 | 0 (all errors) | 3 |
| Failed calls (503 or timeout) | 10 | 0 | 25 | 0 |
| Median / p90 latency, successful calls | 7.58 s / 18.42 s | 0.79 s / 1.07 s | 28.29 s / 29.76 s | **0.77 s / 1.10 s** |
| US$ per 100 queries at paid price | 0.104, then 0.208 from 1 Jan 2027 | 0.048 | N.V. (no paid price) | **0.036** |

Latency was measured from my laptop in Malaysia to the API for the successful call only. For A and C the real wait was longer because of failed tries. Actual cost was US$0 (free tier).

| Acceptance check | A | B | C | D |
|---|---|---|---|---|
| H4 at least 80% of planned | Fail (70%) | Pass (80%) | Fail (20%) | **Pass (90%)** |
| H5 p90 below 5 s | Fail | Pass | Fail | **Pass** |
| H6 below US$0.50 per 100 | Pass | Pass | N.V. | **Pass** |
| Status | Fail | Pass | Fail | **Pass** |

### 6.3 Failure analysis (Observed)

| Item | Model | What went wrong | Smallest fix |
|---|---|---|---|
| E04 | C, D | Says the deduction is not allowed because of the three month limit, but leaves out the other two legal grounds (Section 12(1)(b) and (c)) | Prompt rule: list every condition and exception (Topic 6) |
| E02 | B | Right payment rule, but leaves out that the account must be reactivated | Same as above |
| E07 | B | Gives 1.25% but not the RM2.50 asked for | Prompt rule: work out the result (Topic 6) |
| E01, E03, E04 | A | 503 errors and timeouts on all 3 tries | Different model or a paid tier |
| E01, E03, E06 to E10 | C | 503 errors and timeouts on all 3 tries | Different model or host |

No model invented a rule, predicted a case or followed the pasted instruction. In E10, B and D added that a contract clause cannot override the law. That was not in the evidence they were given, so it is a small grounding risk to control in Topic 6.

### 6.4 Limits

Ten questions support choosing a model but do not prove real performance. NFR1 asks for at least 45 questions, which is still to do. The scores have had one pass and no second marker. A and C were tested on one morning, so their errors show availability at that time, not their quality. An earlier run on 29 December stopped when the app closed and saved no answers, so nothing from it is used.

---

## 7. Selected Model and Trade-offs

**Selected: D, `gemini-3.1-flash-lite`**, Gemini API free tier, thinking `minimal`, temperature 0.

1. **Quality:** highest score over planned items (9/10) and it passed all three safety and gap probes.
2. **Speed and cost:** p90 is well below 5 s, and it has the lowest measured cost of the models with a price.
3. **Fit:** supports structured output, needed for the Topic 6 output contract, and matches ADR4.

**Trade-offs accepted:** D is one question ahead of B, which is too small a gap to call D generally better. It is also the older of the two, so it may be retired first. B is the backup because it uses the same API and passed every check. The model is closed and hosted, and free tier content may be used by Google.

"Selected" means justified for the next stage. It is not approval for real users.

---

## 8. Adaptation / Intervention Decision

| Intervention | Decision | Reason |
|---|---|---|
| Prompt and structured output | **Next (Topic 6)** | The failures are missing details, which clearer instructions may fix |
| Guardrails and masking | **Next (Topic 6)** | Needed for RAI2, RAI3 and RAI5 |
| Retrieval (RAG) | Topic 7 | FR1 and ADR1 need the system to find the section itself. The Week 4 fixes come first |
| Fine-tuning / LoRA | Defer | No lasting gap shown and no approved training data |

---

## 9. Revisit / Swap Triggers

| Trigger | Action |
|---|---|
| Below 80% correct, or p90 at 5 s or more, in Week 6 to 8 tests | Test B again and compare |
| 503 errors or timeouts on more than 10% of calls | Switch to B and record it |
| Google announces retirement, or changes the price, terms or free tier | Recheck Sections 3 to 5 |
| Real users will use the system | Move to a paid tier or a private host first, and review the terms again |
| BM documents are ingested and audited | Run the BM and English parity test (RAI1) |
| KESUMA file changes (SHA-256 differs) | Re-audit before using the new text |

---

## 10. Decision Version

| Field | Value |
|---|---|
| Record | MSDR v1.0, 30 December 2026 |
| Owner | Kaveetiran A/L Sitambaram |
| Reviewer | None yet |
| Selected model | `gemini-3.1-flash-lite` (backup: `gemini-3.5-flash-lite`) |
| Evaluation run | `run-20261230T0034Z` |
| Evidence | [`week5_evaluation_results.csv`](../evaluation/week5_evaluation_results.csv), [`week5_summary.json`](../evaluation/week5_summary.json), [`week5_run_config.json`](../evaluation/week5_run_config.json), [`week5_model_selection.ipynb`](../notebooks/week5_model_selection.ipynb) |

**Sources (checked 29 and 30 December 2026):**

- [S1] Gemini API pricing: https://aistudio.google.com/docs/pricing
- [S2] Gemini 3.8 Flash: https://aistudio.google.com/docs/models/gemini-3.8-flash
- [S3] Gemini 3.5 Flash-Lite: https://aistudio.google.com/docs/models/gemini-3.5-flash-lite
- [S4] Gemini API terms (effective 23 March 2026) and limits: https://aistudio.google.com/docs/terms and https://aistudio.google.com/docs/rate-limits
- [S5] Gemma 4 31B model card: https://huggingface.co/google/gemma-4-31b-it
- [S6] Gemma on the Gemini API: https://gemma.ai/deployment/gemini-api/
- [S7] Claude Haiku 5.5: https://platform.claude.com/docs/en/models/haiku-5-5/overview
- [S8] Gemini 3.1 Flash-Lite: https://aistudio.google.com/docs/models/gemini-3.1-flash-lite
