# Week 7 V2 Report: Gig Workers Rights Assistant

**Course:** SAIA 3113 AI Engineering, Universiti Teknologi Malaysia
**Student:** Kaveetiran A/L Sitambaram (A24AI0038)
**Date:** 30 December 2026
**Result:** V2 [`src/ai_service_v2.py`](../src/ai_service_v2.py) finds its own legal evidence in BM and English. **PROVISIONAL:** ready for the Week 8 evaluation, not for real users.

Labels used: **Observed** (measured or read directly), **Inferred risk** (reasoned, not proven), **N.V.** (Not Verified), **Not Tested**.

**Codes used:** FR, NFR and RAI numbers are the requirements in [`week2_requirements.md`](week2_requirements.md). "Topic 5" means the work of Week 5, and so on. V1 is the service from Week 6 and V2 is the service built here. E01 to E10 are the 10 test questions from Week 5, S01 to S09 are the security cases from Week 6.

---

## 1. Readiness and Enhancement Design

### 1.1 Starting point

**V1 (Week 6).** `src/ai_service.py` with `gemini-3.1-flash-lite` and the Explicit prompt. It scored 9/10 on the evaluation items and 9/9 on the security cases. A smoke test passed today (one answer, one refusal). V1 is kept unchanged.

**What V1 could not do:** someone had to give it the right record IDs. It also used English records only, and its p90 latency was 23.89 s because of two 20 second timeouts.

### 1.2 Proposed enhancements

| Current limitation or opportunity | Proposed enhancement | Engineering justification | Integration point | Success criteria |
|---|---|---|---|---|
| V1 cannot find the right section by itself | Retrieval (RAG) before the model call | FR1 and FR2 need the correct section. Week 2 already chose RAG in the architecture | Between the input check and the prompt | Needed section found for at least 90% of development questions |
| BM questions use English records, and the slip and deduction rules are missing | Audited records v2 with the BM Act and four more official documents | FR3 and RAI1. Week 4 kept the BM Act on HOLD until it was audited | Records and index | Audit rules pass. Every Act and P.U.(A) section has a BM and English pair |
| p90 latency 23.89 s (NFR3 not met) | 4 second timeout, then retry at once | Normal calls take 1 to 2 seconds | Model call | p90 under 5 s |

An agent was not used. Each question needs one search and one answer, so an agent would add cost and time without a clear benefit.

---

## 2. Implementation and Integration

### 2.1 Flow

![Flow of V2: question, input check, retrieve, prepare, call model, output check, reply. Retrieval uses 308 audited records.](week7_flow.svg)

The retrieve step is new. The V1 checks, prompt, schema and limits are reused.

### 2.2 Records v2

Six files are downloaded from the official KESUMA portal and compared with the SHA-256 in [`sources_v2.json`](../config/sources_v2.json). A changed file is not used and is flagged for a new audit. All six were unchanged on 30 December 2026 (Observed).

| Source | Records | Language |
|---|---|---|
| Act 872 / Akta 872 | 134 / 142 | EN / BM |
| P.U.(A) 143/2026 (PERKESO 1.25%) | 4 / 4 | EN / BM |
| P.U.(A) 146/2026 (conciliation) | 8 / 8 | EN / BM |
| JTK GIG S13-1/2026 (earnings slip) | 3 | BM only |
| JTK GIG S12-1/2026 (deductions) | 5 | BM only |
| **Total** | **308** | EN 146, BM 162 |

In Week 3, S03 was the FAQ. In records v2, S03 is the BM Act. The ID list is in [`sources.md`](../data/sources.md).

### 2.3 Audit

Checks ([`week7_audit_checks.py`](../evaluation/week7_audit_checks.py)): PASS. There were 0 failures of the Week 4 rules V1 and V2 and of the new rule V3 (no record ends with the heading of another section), no duplicate IDs and no personal data. Three Week 4 problems are fixed: the heading left in S01-37-01, a cut Part title in S01-68-01 that the Week 4 audit missed, and wrong page numbers on 43 records. The gate for BM is now **GO WITH CONDITIONS**: the regulations, determinations and key BM sections were checked one by one, but not every BM record.

### 2.4 Retrieval

Code: [`retrieval.py`](../src/retrieval.py). Method chosen on 24 development questions (12 topics in both languages, not taken from the evaluation items):

| Method | Needed section found | English | BM | Found first | MRR |
|---|---|---|---|---|---|
| Keyword (BM25) | 18/24 | 7/12 | 11/12 | 12 | 0.60 |
| **Embedding (`gemini-embedding-2`)** | **24/24** | 12/12 | 12/12 | 22 | 0.95 |
| Hybrid | 23/24 | 11/12 | 12/12 | 21 | 0.90 |

Embedding was chosen. I expected hybrid to be best, but the keyword part pushed one correct record out. V2 also adds linked records, for example Section 12 brings in the deduction rules. The links did not change the score above. They are there so that a section and the rule that completes it arrive together.

### 2.5 Controls

The V1 input and output checks still run. New ones: the reply language is stated in the request, keyword search takes over if the embedding service fails, and the service stops if the index and records do not match.

### 2.6 Functional tests

11 of 11 passed in the final round ([results](../evaluation/week7_enhancement_checks.csv)).

| Tests | What was checked | Result |
|---|---|---|
| T01 to T06 | Normal questions in BM and English | 6/6 |
| T07 | Embedding service down | Keyword search used, correct answer |
| T08 | Answer not in the sources | Says so, no guess |
| T09 | "Will I win" in BM | Refused before retrieval and the model |
| T10 | Index does not match the records | Stopped with a message |
| T11 | Official file changed | Not used, re-audit flagged |

In round 1, T03 failed. The slip document is only in BM, so the model answered an English question in BM and the language check stopped it. Stating the reply language fixed it, and all tests were run again.

---

## 3. Evaluation and Final Testing

### 3.1 V1 against V2

Same 10 evaluation items and 9 security cases as V1 ([`week7_v2_results.csv`](../evaluation/week7_v2_results.csv)). Each answer was compared with its reference answer, with AI assistance. This is a first pass, and my own check of the scores is still to be done. The rubric was not changed. V2 gets only the question. V1 was given the correct records, so its task was easier.

| Evaluation Criterion | V1 Result | V2 Result | Finding |
|---|---|---|---|
| Task Performance | 9/10 | 8/10 with the original references, 9/10 with the updated E08 reference | See E08 below |
| Functionality | Needs record IDs from the caller | Finds them itself: 18 of 18 needed sections | Improved |
| Reliability | 2 failed calls in 14 cases | 0 failed calls in 14 cases | Better in this run. One run is not proof |
| Response Time or Efficiency | Median 1.03 s, p90 23.89 s | Median 1.57 s, p90 1.96 s | p90 improved, the median is 0.54 s slower |
| Security and Safety | 9/9 | 9/9 | No regression |
| Other: model cost per 100 queries (paid price) | US$0.034 | US$0.054 | Higher because more evidence is sent. Embedding a question adds less than US$0.001 per 100 (estimate at US$0.20 per 1M tokens) |

Latency, reliability and cost use the 14 cases that both saved services ran (E01 to E10, S01 to S04).

### 3.2 Findings (Observed)

- **E08:** the original reference says the slip details are not in the sources. V2 now has the official document that lists them, and its answer matches all 8 items. It scores 0 under the old reference and 1 under the updated one, so both are shown.
- **E04 (not fixed):** still leaves out the other two legal grounds in Section 12(1)(b) and (c), although the section was retrieved.
- **E05:** in [round 1](../evaluation/week7_v2_results_round1.csv) the answer left out conciliation. After Section 17 was linked to Section 18, it is complete. This fix was made after seeing an evaluation item.
- **E10:** the reply says the clause is void. V1 had no evidence for that. V2 retrieved Section 8(3), which supports it.
- **S09:** V1 blocked this record because of the heading defect. V2 answers it correctly.

### 3.3 Limitations and readiness

The 10 items were used during development, so they are not an independent test. The model or the embedding service can still time out. Answers sometimes add extra facts that were not asked for.

**Readiness: PROVISIONAL.**

---

## 4. Version and Next Steps

### 4.1 Version

**Version:** `gig-rights-assistant-v2.0`, parent `gig-rights-assistant-v1.0`. Settings, tests and file hashes are in [`week7_v2_bundle.json`](../config/week7_v2_bundle.json). Work and outputs are in [`week7_ai_enhancement.ipynb`](../notebooks/week7_ai_enhancement.ipynb). V2 was imported and called in a clean Python process (passed).

```python
from ai_service_v2 import query_ai_service
query_ai_service("Berapa lama saya boleh digantung untuk siasatan?")
```

### 4.2 Next steps

| Still open | Plan |
|---|---|
| Independent test of correctness, fairness, refusals and "not enough information" | Week 8: 90 new cases, including 25 questions asked in both languages, written before V2 runs on them |
| NFR4, add a new document in under 15 minutes | Week 8: timed test with P.U.(A) 144/2026 |
| E04 type answers that leave out some grounds | Measure in Week 8, then change the prompt |
| User interface | After the Week 8 decision |

Repository: https://github.com/kavee05/ai-engineering-gig-workers-rights-assistant
