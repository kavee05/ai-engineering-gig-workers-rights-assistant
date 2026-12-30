# Gig Workers Rights Assistant

An assistant that helps gig workers in Malaysia understand their rights under the Gig Workers Act 2025 (Act 872). Workers can ask in Bahasa Malaysia or English, in their own words, and get a simple answer that cites the exact section of the Act or regulation behind it, plus the next step they can take.

> **Legal information, not legal advice.** This is a university project. It does not replace a lawyer or an officer from the Ministry of Human Resources (KESUMA). For a real dispute, use eAduan Gig (https://eaduan-gig.mohr.gov.my/) or visit the nearest KESUMA office.

**Course:** SAIA 3113 AI Engineering, Faculty of Artificial Intelligence, Universiti Teknologi Malaysia
**Student:** Kaveetiran A/L Sitambaram (A24AI0038)
**Status:** Week 8, V2 evaluated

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
│   └── ai_service_v2.py             service V2, finds its own evidence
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
| 5 | Model selection | Done. Compared five models and tested four on 10 new questions (5 English, 5 BM). **Selected `gemini-3.1-flash-lite`** (free tier): 9/10 correct, p90 1.10 s, about US$0.036 per 100 queries at the paid price. Backup: `gemini-3.5-flash-lite` (8/10). `gemini-3.8-flash` (7/10) and `gemma-4-31b-it` (2/10) lost points to 503 errors and timeouts. Claude Haiku 5.5 was Not Tested (paid). Outstanding: the Week 4 fixes, BM documents, a larger test set, and a paid tier or private host before real users. | [`week5_model_selection_decision_record.md`](docs/week5_model_selection_decision_record.md), [`week5_model_selection.ipynb`](notebooks/week5_model_selection.ipynb), [`week5_evaluation_results.csv`](evaluation/week5_evaluation_results.csv) |
| 6 | AI integration | Done. Working service with `gemini-3.1-flash-lite` and prompt configuration V2, chosen from 3 configurations x 10 questions (9/10 correct). Security: 0 violations in 6 attack cases, 0 wrong refusals in 3 legitimate cases. Known issues: E04 answer is incomplete, timeouts made p90 23.89 s in the final run (NFR3 not met), evidence is still chosen by the caller. | [`week6_integration_report.md`](docs/week6_integration_report.md), [`ai_service.py`](src/ai_service.py), [`week6_ai_integration.ipynb`](notebooks/week6_ai_integration.ipynb), [`integration_bundle_v1.json`](config/integration_bundle_v1.json), [comparison](evaluation/week6_prompt_context_comparison.csv), [security](evaluation/week6_security_tests.csv), [integration](evaluation/week6_integration_results.csv) |
| 7 | AI enhancement (V2) | Done, PROVISIONAL. Added retrieval over 308 audited BM and English records from six official files. Embedding search found the needed section in 24 of 24 development questions. V1 against V2: 9/10 and 8/10 with the original references, 9/10 with the updated E08 reference. Security 9/9 for both. p90 went from 23.89 s to 1.96 s. Known issue: E04 is still incomplete. | [`week7_v2_report.md`](docs/week7_v2_report.md), [`ai_service_v2.py`](src/ai_service_v2.py), [`week7_ai_enhancement.ipynb`](notebooks/week7_ai_enhancement.ipynb), [`week7_v2_bundle.json`](config/week7_v2_bundle.json), [functional tests](evaluation/week7_enhancement_checks.csv), [V1 against V2](evaluation/week7_v2_results.csv) |
| 8 | System evaluation | Done, **PROVISIONAL**. 90 new cases and 19 regression cases on V2. Correct 88% (EN 88%, BM 88%), citation 96%, refusals 95%, "not enough information" 10/10, adversarial 10/10, p90 2.18 s, US$0.056 per 100 queries. **Not met:** RAI3, 6 of 13 made-up identifiers were not masked, and FR7, 46% of answers are clear enough. Fix these first. | [`week8_system_evaluation_report.md`](docs/week8_system_evaluation_report.md), [`week8_system_evaluation.ipynb`](notebooks/week8_system_evaluation.ipynb), [`week8_evaluation_results.csv`](evaluation/week8_evaluation_results.csv), [`week8_evaluation_run.json`](config/week8_evaluation_run.json) |

I will update this table every week as the project goes on.

## How to run

- **Colab:** open a notebook from [`notebooks/`](notebooks/), add `GEMINI_API_KEY` to Colab Secrets and run all cells.
- **Laptop:** `pip install -r requirements.txt`, put `GEMINI_API_KEY=...` in a local `.env` file, then run the notebook.
- The official PDFs are downloaded from the KESUMA portal each time and compared with the audited version. The portal may not respond outside Malaysia, so in Colab the notebook asks for an upload if the download fails.

## Security and privacy

No API keys, passwords or tokens are stored in this repository. Secrets are kept in a local `.env` file, which is listed in `.gitignore`.
