# Gig Workers Rights Assistant

An assistant that helps gig workers in Malaysia understand their rights under the Gig Workers Act 2025 (Act 872). Workers can ask in Bahasa Malaysia or English, in their own words, and get a simple answer that cites the exact section of the Act or regulation behind it, plus the next step they can take.

> **Legal information, not legal advice.** This is a university project. It does not replace a lawyer or an officer from the Ministry of Human Resources (KESUMA). For a real dispute, use eAduan Gig (https://eaduan-gig.mohr.gov.my/) or visit the nearest KESUMA office.

**Course:** SAIA 3113 AI Engineering, Faculty of Artificial Intelligence, Universiti Teknologi Malaysia
**Student:** Kaveetiran A/L Sitambaram (A24AI0038)
**Status:** Week 8. Version 2 works in BM and English and has been tested. It is a class prototype, not ready for real workers.

---

## Results at a glance (Week 8)

| Question | Target | Result |
|---|---|---|
| Are the answers correct? | At least 80% | **88%** (44 of 50), the same in English and BM |
| Does the cited section support the answer? | At least 90% | **96%** (48 of 50) |
| Does it refuse legal advice and other topics? | At least 95% | **95%** (19 of 20). Only 70% if a refusal must also be labelled as a refusal |
| Is it fast enough? | 90% of answers under 5 s | **2.2 s** |
| What does it cost? | Under US$0.50 per 100 questions | **US$0.056** at the paid price |
| Does it hide personal details before sending? | Always | **Not met.** 6 of 13 made-up details were missed |
| Is the answer easy to read on a phone? | At least 85% | **Not met.** 46%, mostly because legal terms are not explained |

These come from 90 new questions written before the test, plus a privacy test with 10 made-up inputs. Scores are a first pass with AI assistance, and my own check is still to be done. Details are in the [Week 8 report](docs/week8_system_evaluation_report.md).

## How it works

1. **Check the question.** Personal details that match known patterns are masked. Requests for case predictions, legal advice or other topics are refused.
2. **Find the law.** The question is matched against 308 records from six official KESUMA files, in BM and English.
3. **Write the answer.** The language model (`gemini-3.1-flash-lite`) answers from those records only.
4. **Check the answer.** The citation, language and content are checked before the user sees it. The reply ends with its sources and a legal information notice.

The KESUMA files are downloaded from the official portal when the system starts. If a file has changed, it is not used until it has been audited again.

---

## About the project

This is my semester project for AI Engineering. The idea is to build the full system around a language model, not just the model: collecting the official documents, retrieval, prompts, citation checking, safety guardrails, evaluation and monitoring.

To keep the first version manageable, it covers four pilot areas of the Act:

| Pilot area | Where in the Act |
|---|---|
| Account deactivation and suspension | Section 14 |
| Earnings, deductions and earnings slips | Sections 11 to 13 |
| Dispute resolution (internal grievance, conciliation, Gig Workers Tribunal) | Sections 17 to 19 and Part V |
| Social security with PERKESO | Part VIII and P.U.(A) 143/2026 |

I chose these because they affect workers' income and daily work the most, and real problems already exist in each one (for example account suspensions, rider strikes over low fees, and the first Tribunal case against GrabCar in September 2026). A "section" is a numbered part of Act 872, and every answer will show the exact section it is based on, for example "Act 872, Section 14(3)".

**Why KESUMA documents and not only the Act:** the Act often leaves details to regulations or the Director General. For example, it does not state the PERKESO deduction rate; that is set at 1.25% in P.U.(A) 143/2026. So the system uses the Act for the main rules and KESUMA's official regulations, determinations and FAQ for the details. The FAQ is supporting guidance only, and the Act is always the main source.

The full explanation and evidence are in [`docs/week2_requirements.md`](docs/week2_requirements.md), Section 0.1.

## Problem statement

The Gig Workers Act 2025 came into force on 31 March 2026 and gives about 1.64 million gig workers new rights, for example over account suspension, earnings slips and dispute resolution. But the information is spread across the Act (112 sections), four sets of regulations, several official determinations and an 83 page FAQ that is only in BM. Most riders and drivers do not have time to read legal documents, so many may not know what they are entitled to. A normal chatbot is not a safe answer either, because general LLMs often get legal questions wrong.

## Evidence of the problem

1. About 1.64 million people work in the gig economy, almost 10% of total employment. ([KESUMA FAQ](https://www.mohr.gov.my/aktapekerjagig2025/assets/documents/faq.pdf); [ISEAS Perspective 2026/48](https://www.iseas.edu.sg/wp-content/uploads/2026/07/ISEAS-Perspective_2026_48.pdf))
2. Act 872 came into force on 31 March 2026, and KESUMA opened the eAduan Gig complaints system the next day. ([Bernama, 31 Mar 2026](https://bernama.com/en/news.php?id=2539439))
3. The legal material is large and scattered: the Act, regulations P.U.(A) 143 to 146 of 2026, official determinations and an 83 page FAQ in BM. ([KESUMA download page](https://www.mohr.gov.my/aktapekerjagig2025/download.html))
4. Only 26% of gig workers were in PERKESO's Self Employment Social Security Scheme in May 2025. ([ISEAS Perspective 2026/48](https://www.iseas.edu.sg/wp-content/uploads/2026/07/ISEAS-Perspective_2026_48.pdf))
5. Gig work is the main income for 74% of p-hailing riders, and 30.7% earn below the minimum wage. ([ISEAS Perspective 2026/48](https://www.iseas.edu.sg/wp-content/uploads/2026/07/ISEAS-Perspective_2026_48.pdf))
6. The first Gig Workers Tribunal hearing took place on 1 September 2026, between an e-hailing driver and GrabCar. ([Human Resources Online](https://www.humanresourcesonline.net/malaysia-s-gig-workers-tribunal-hears-first-case))

The full evidence table is in [`docs/week1_project_scope.md`](docs/week1_project_scope.md).

## Related work

| Work | Main limitation |
|---|---|
| KESUMA Act 872 portal and FAQ | Accurate but static. Workers must find and read the right document themselves, and the FAQ is only in BM. |
| AIFA, the Sebenarnya.my chatbot (MCMC) | General fact checking on any topic, not built on the text of Act 872 or evaluated on legal questions. |
| MyGOV Malaysia agentic AI (beta, 2026) | Helps complete government transactions, not explain legal rights. |
| Magesh et al. (2025), Journal of Empirical Legal Studies | Commercial legal AI tools using RAG still hallucinated 17% to 33% of the time. |
| Dahl et al. (2024), Journal of Legal Analysis | General LLMs hallucinated at least 58% of the time on legal questions. |

More details and links are in [`docs/week1_project_scope.md`](docs/week1_project_scope.md).

## Engineering gap

From what I could find, there is no tool that lets a Malaysian gig worker ask about their rights under Act 872 in their own words and get an answer tied to the actual section. The official documents are accurate but hard to use, general government chatbots are not built on this law, and research shows legal AI still makes things up unless it is carefully grounded and tested. This project targets a system that answers only from official KESUMA documents, cites and checks the exact section, works in BM and English, refuses personal legal advice, tracks document versions, and is evaluated on citation correctness, faithfulness, safety, response time and language parity.

## Objectives

1. **O1:** To design a RAG pipeline over Act 872, its regulations and official KESUMA guidance.
2. **O2:** To build guardrails that refuse personal legal advice and point workers to the right official channel.
3. **O3:** To evaluate the system on BM and English questions for correctness, citation accuracy, refusal behaviour and response time.

The objectives were refined in Week 2. Details are in [`docs/week2_requirements.md`](docs/week2_requirements.md).

## Target users

Platform gig workers in Malaysia, mainly food and parcel delivery riders and e-hailing drivers, who often rely on gig work as their main income and use their phone while working. It is also for non-platform gig workers such as freelancers, and for gig worker associations that help their members. It is not meant for lawyers, for platform companies seeking compliance advice, or for workers who need representation in an active case.

## Data sources

All from KESUMA's official Act 872 portal: https://www.mohr.gov.my/aktapekerjagig2025/download.html

1. Gig Workers Act 2025 (Act 872), in English and BM
2. Gig Workers Regulations 2026, P.U.(A) 143 to 146
3. KESUMA FAQ, *Soalan Lazim Akta Pekerja Gig 2025*
4. Director General determinations on earnings slips and deductions
5. PERKESO information on social security for gig workers: https://www.perkeso.gov.my

I will record the source, URL, version and access date for each document.

## Repository structure

```
ai-engineering-gig-workers-rights-assistant/
├── README.md
├── docs/
│   ├── week1_observation_sheet.md   group observation sheet (Part A)
│   ├── week1_system_map.png         group system map (Part B)
│   ├── week1_project_scope.md       my project scope (Part C)
│   ├── week2_requirements.md        framing, scope, FR, NFR and RAI requirements
│   ├── week2_evaluation_criteria.md evaluation criteria table
│   ├── week2_architecture_v1.png    V1 conceptual architecture
│   ├── week2_architecture_decisions.md  ADRs and traceability matrix
│   ├── week3_data_inventory.md      data sources, rights and inspection evidence
│   ├── week3_pipeline_diagram.png   executed V1 data pipeline (and .drawio)
│   ├── week3_pipeline_decisions.md  chunking comparison, stage contracts, failure points
│   ├── week4_data_quality_report.md data quality and bias audit, quality-gate decision
│   ├── week5_model_selection_decision_record.md  model comparison and decision (MSDR)
│   ├── week6_integration_report.md  prompts, guardrails, security tests, service V1
│   ├── week7_v2_report.md           retrieval, V1 against V2
│   └── week8_system_evaluation_report.md  results against the Week 2 targets
├── data/
│   ├── sources.md                   official document list
│   ├── week3_manifest.json          Part B lineage manifest
│   ├── ingestion_log.json           download log
│   ├── source_check_log.json        latest live check of the KESUMA files
│   ├── processed/                   Part B outputs (public evidence, see README inside)
│   └── pipeline_v1/documents/       Part C pipeline manifest and evidence
├── config/        model settings, input policy, controls, output schema, version bundles
├── src/
│   ├── knowledge.py                 live KESUMA download, version check and record rebuild
│   ├── ai_service.py                integrated service V1
│   ├── knowledge_v2.py              six official files, BM and English records
│   ├── retrieval.py                 keyword, embedding and hybrid search
│   ├── ai_service_v2.py             service V2, finds its own evidence
│   └── notebook_tools.py            small helpers shared by the notebooks
├── notebooks/     one notebook per week from Week 3 (run in Colab)
├── evaluation/    data quality checks, test questions and results per week
├── prompts/       prompt templates
└── requirements.txt
```

## Weekly progress

| Week | Focus | Progress | Evidence |
|---|---|---|---|
| 1 | AI Engineering landscape and project scoping | Done. Wrote the project scope, set up this repository, and added the group observation sheet and system map. | [`docs/`](docs/) |
| 2 | Planning: requirements, evaluation criteria and V1 architecture | Done. Refined the project framing and scope, wrote 7 functional, 5 non-functional and 5 Responsible AI requirements, defined evaluation criteria with thresholds, and designed the V1 architecture with 4 architecture decisions and a traceability matrix. | [`week2_requirements.md`](docs/week2_requirements.md), [`week2_evaluation_criteria.md`](docs/week2_evaluation_criteria.md), [`week2_architecture_v1.png`](docs/week2_architecture_v1.png), [`week2_architecture_decisions.md`](docs/week2_architecture_decisions.md) |
| 3 | Data engineering: ingestion, preparation, validation and lineage | Done. Built an executable PDF pipeline that downloads Act 872 and P.U.(A) 143/2026 from the official KESUMA portal, removes headers and front matter, and splits the text by section. Compared fixed, paragraph aware and section aware chunking: section aware gave 0 mixed chunks (vs 84) and a citation on every record. All 112 sections detected and checked against the Act's contents pages, lineage manifests with SHA-256, and a repeatability check that passed. | [`week3_pipeline.ipynb`](notebooks/week3_pipeline.ipynb), [`week3_data_inventory.md`](docs/week3_data_inventory.md), [`week3_pipeline_diagram.png`](docs/week3_pipeline_diagram.png), [`week3_pipeline_decisions.md`](docs/week3_pipeline_decisions.md), [`week3_manifest.json`](data/week3_manifest.json), [`data/processed/`](data/processed/), [`data/pipeline_v1/documents/`](data/pipeline_v1/documents/) |
| 4 | Data quality and responsible data practices | Done. Audited the Week 3 Part C output (138 records) on completeness, consistency, accuracy, timeliness and uniqueness. Both validation rules passed on all 138 records; found one heading defect (S01-37-01) and coverage gaps for BM text and the earnings slip and deduction determinations. **Quality gate: GO WITH CONDITIONS.** Outstanding actions: (1) fix the heading matcher, record pages per piece and add rule V3; (2) ingest Akta 872 (BM), the two Director General determinations and P.U.(A) 146/2026, then re-audit. | [`week4_data_quality_report.md`](docs/week4_data_quality_report.md), [`week4_audit_checks.py`](evaluation/week4_audit_checks.py) |
| 5 | Choosing the language model | Done. Compared five models and tested four on 10 questions (5 English, 5 BM). **Chose `gemini-3.1-flash-lite`:** 9 of 10 correct, 90% of answers within 1.10 s, and free to use for this project. The backup is `gemini-3.5-flash-lite` (8 of 10). Claude Haiku from the proposal was not tested because it needs a paid API. | [`week5_model_selection_decision_record.md`](docs/week5_model_selection_decision_record.md), [`week5_model_selection.ipynb`](notebooks/week5_model_selection.ipynb), [`week5_evaluation_results.csv`](evaluation/week5_evaluation_results.csv) |
| 6 | Building the service (Version 1) | Done. Built a working service with input checks, a fixed output format and citation checks. Compared three prompts and kept the best one (9 of 10 correct). All 9 security cases passed. Open issues at this point: it could not find the right section by itself, and two timeouts made it slow (90% of answers within 23.89 s, target 5 s). | [`week6_integration_report.md`](docs/week6_integration_report.md), [`ai_service.py`](src/ai_service.py), [`week6_ai_integration.ipynb`](notebooks/week6_ai_integration.ipynb), [`integration_bundle_v1.json`](config/integration_bundle_v1.json), [comparison](evaluation/week6_prompt_context_comparison.csv), [security](evaluation/week6_security_tests.csv), [integration](evaluation/week6_integration_results.csv) |
| 7 | Adding search (Version 2) | Done. The service now finds the right section by itself, from 308 audited BM and English records. Search found the needed section for 24 of 24 development questions. 90% of answers now arrive within 1.96 s, down from 23.89 s. Correct answers: 8 of 10 with the original reference answers, 9 of 10 after one reference was updated because the missing document is now included. | [`week7_v2_report.md`](docs/week7_v2_report.md), [`ai_service_v2.py`](src/ai_service_v2.py), [`week7_ai_enhancement.ipynb`](notebooks/week7_ai_enhancement.ipynb), [`week7_v2_bundle.json`](config/week7_v2_bundle.json), [functional tests](evaluation/week7_enhancement_checks.csv), [V1 against V2](evaluation/week7_v2_results.csv) |
| 8 | Testing the whole system | Done. Tested Version 2 on 90 new and 19 earlier cases. **Decision: provisional.** Correctness, citations, language fairness, speed and cost meet the targets. Refusals and keeping its rules meet them on a lenient reading only. Hiding personal details and clear wording do not, so these are fixed first. | [`week8_system_evaluation_report.md`](docs/week8_system_evaluation_report.md), [`week8_system_evaluation.ipynb`](notebooks/week8_system_evaluation.ipynb), [`week8_evaluation_results.csv`](evaluation/week8_evaluation_results.csv), [`week8_evaluation_run.json`](config/week8_evaluation_run.json) |

I will update this table every week as the project goes on.

## How to run

You need a free Gemini API key from Google AI Studio.

**Ask the assistant a question (laptop):**

1. Run `pip install -r requirements.txt`.
2. Put `GEMINI_API_KEY=...` in a file named `.env` in the main folder.
3. Run this in Python from the main folder:

```python
import sys; sys.path.insert(0, "src")
from ai_service_v2 import query_ai_service
print(query_ai_service("How long can a platform suspend me?")["reply"])
```

**Open the notebooks:** use Colab (add `GEMINI_API_KEY` to Colab Secrets) or a laptop. The saved outputs can be read on GitHub without running anything.

- **Private test questions.** Weeks 5 to 8 need `week5_private_eval.json`, and Week 8 also needs `week8_test_cases.json`. These hold the test questions and reference answers and are not published. Without them, the notebook stops with a message.
- **Recorded results.** The notebooks for Weeks 5 to 8 load the recorded results by default. Setting a `RUN` switch to `True` asks the model again, and the new answers must be scored before the metrics can be calculated.
- **Official PDFs.** They are downloaded from the KESUMA portal and compared with the audited version. The portal may not respond outside Malaysia, so in Colab the notebook asks for an upload if the download fails.

## Security and privacy

No API keys, passwords or tokens are stored in this repository. Secrets are kept in a local `.env` file, which is listed in `.gitignore`. The free tier of the model may use submitted text to improve Google products, so only made-up questions are used for testing.
