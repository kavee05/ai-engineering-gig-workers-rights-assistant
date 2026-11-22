# Week 4 Data Quality & Bias Report: Gig Workers Rights Assistant

**Course:** SAIA 3113 AI Engineering, Universiti Teknologi Malaysia
**Student:** Kaveetiran A/L Sitambaram (A24AI0038)
**Audit date:** 23 November 2026
**Quality-gate decision:** **GO WITH CONDITIONS** (see Section 8)

Labels used: **Observed** (checked directly), **Inferred risk** (reasoned, not proven), **N.V.** (Not Verified).

---

## 1. Project and Data Overview

| Field | Response |
|---|---|
| Project and purpose | Gig Workers Rights Assistant: answers gig workers' questions about the Gig Workers Act 2025 (Act 872) in BM or English, citing the exact section. Users are p-hailing riders, e-hailing drivers and other gig workers. AI task: retrieval grounded question answering. |
| Two Topic 2 requirements | **FR2 / NFR2 (with RAI4):** every answer cites a section that exists and supports it. Needs each record to carry a correct section number, title, page and citation. **FR1 / NFR1:** answers come from the actual legal text of the four pilot areas. Needs complete, faithful text of Sections 11 to 14, 17 to 19, Part V and Part VIII, plus the 1.25% rate in P.U.(A) 143/2026. |
| Pathway and data type | Pathway A (PDF / text), section level text records |
| Audited output | Topic 3 **Part C** output `data/pipeline_v1/documents/prepared_text.jsonl` with manifest `data/pipeline_v1/documents/pipeline_manifest.json`. The full file is git-ignored (Act publisher notice), so it was rebuilt on 23 Nov 2026 by running `notebooks/week3_pipeline.ipynb`. Every record's `text_sha256` matched the committed evidence file `data/pipeline_v1/documents/prepared_text.evidence.jsonl` (138 of 138), so the audited file is the same as the Week 3 output. |
| Source and access | S01 Act 872 (English), SHA-256 `632727cc...d270ab`, gazette 31 Dec 2025. S02 P.U.(A) 143/2026, SHA-256 `5109d086...4dae9`, gazette 30 Mar 2026. Both public on the KESUMA Act 872 portal. Sharing of full text restricted (Section 6). |
| Population and sample | Population: **138 records** (134 from S01, 4 from S02). Unit: one prepared record (a section or part of a section). Validation rules V1 and V2 were run on **all 138**. Manual inspection sample: **17 records**, chosen purposively: 3 per pilot area plus Section 33 (Tribunal jurisdiction) and Section 83 part 2, and 4 known edge cases (Section 2 definitions, the shortest piece S01-42-03, the Schedule table and the Preamble). Limitation: the sample is not random, so it shows typical and edge behaviour, not a dataset wide error rate. |

The checks are in [`evaluation/week4_audit_checks.py`](../evaluation/week4_audit_checks.py). Results are summarised in Appendix A.

**Checkpoint A1:** if section metadata were missing, FR2 would fail because answers could not be cited. If the earnings slip and deduction determinations are missing (they are, see Section 4), questions on pilot area 2 details could not be answered from the data.

---

## 2. Five-Dimension Quality Scorecard

| Dimension | Finding | Sample / evidence | Impact | Decision |
|---|---|---|---|---|
| Completeness | All 112 sections, the Preamble and the Schedule are present. In the sampled sections the subsection numbers are continuous (Section 14: (1) to (10), Section 19: (1) to (6)). But four official documents needed for pilot area details are **not** in the data: the BM Act (Akta 872), P.U.(A) 144 and 146/2026 (Tribunal and conciliation procedures) and the two Director General determinations (earnings slip and deductions). | Observed: audit script, KESUMA download page checked 23 Nov 2026 | Questions such as "what must my earnings slip show?" cannot be fully answered (FR1); BM users rely on English text (RAI1) | Warning |
| Consistency | Citation format and titles are consistent: 112 of 112 titles match the Act's Arrangement of Sections. However, 30 of 34 multi piece records list the pages of the **whole section**, not of the piece. Example: S01-14-02 lists pages 16 to 18 but its text is only on page 17. | Observed: V1 and page check | A citation could point to a wider page range than needed (NFR2) | Warning |
| Accuracy | V2 found every record's words in order on its listed pages (138 of 138). A stricter supplementary check (8 word phrases found unbroken in the source) gave 100% for 108 records; most lower scores are caused by page headers in the raw PDF. Manual review of the lowest score found **one real defect**: S01-37-01 (Section 37) ends with "Procedures of Tribunal", the heading of Section 38, because the body text says "Procedures" while the contents page says "Procedure". Small spacing errors in S02 ("t he", "purpose s") are copied faithfully from the source PDF. | Observed: V2, supplementary check, manual review of S01-37-01 against page 27 | Extra heading text could add noise to retrieval for Section 37; citation is still correct | Review |
| Timeliness | Source SHA-256 values are unchanged from Week 3. The portal still lists the same documents and the files show Last-Modified 23 Oct 2026. Act in force since 31 Mar 2026. Whether any amendment was gazetted outside the KESUMA portal: **N.V.** (Federal Gazette not searched). | Observed: re-download and checksum comparison; HTTP headers | Data is current for the portal versions; an unseen amendment would make answers out of date | Pass (one item N.V.) |
| Uniqueness | 0 duplicate record IDs. 1 pair of identical texts: S01-75-02 and S01-102-02 are both subsection (4) on compounding offences, repeated in the Act for Part VII and Part IX. This is a **valid exception**, not a duplicate error, because they are different provisions with different citations. | Observed: audit script, checked against the Act | Keep both; retrieval may return either, both are correct | Pass |

---

## 3. Validation Findings

| Rule | Risk / requirement | Condition | Items tested | Result | Action |
|---|---|---|---|---|---|
| **V1** Citation metadata | Wrong or missing citation (FR2, NFR2, RAI4) | Every record has a non empty `cite`; `section` is 1 to 112, Preamble or Schedule for S01 (Preamble, 1, 2 or 3 for S02); the title equals the Act's Arrangement of Sections; pages are inside the document; for the first piece the section number appears on the first listed page | 138 (all) | **138 pass, 0 fail** | Hard fail: the pipeline must stop if any record fails |
| **V2** Faithful text | Text changed, lost or invented during cleaning (FR1, NFR1) | The record's words appear in the same order in the raw pypdf text of its listed pages (independent of the pipeline's cleaning code) | 138 (all) | **138 pass, 0 fail** | Hard fail: quarantine the record and recheck the source page |

**Limit of V2 (observed):** V2 passed S01-37-01 because the extra heading words do exist in the source, just on the next page. V2 checks that nothing is invented, but not that nothing extra is attached from a neighbouring section. A third rule is proposed in Section 7.

---

## 4. Duplicate, Anomaly and Coverage Findings

**Duplicates and anomalies (observed):** no duplicate IDs; one valid duplicate text pair (see the scorecard above); one trailing heading defect (S01-37-01); the Schedule record repeats its column labels "(1) No. (2) Service" twice because the table continues over two pages; S02 has four small spacing errors from the source PDF.

**Records per pilot area (observed):** deactivation 3, earnings 3, disputes 30 (Sections 17 to 19 and Part V), social security 22 from the Act plus 4 from P.U.(A) 143/2026.

| In-scope category | Expected evidence | Observed evidence / gap | Possible effect |
|---|---|---|---|
| Pilot area 2: earnings, deductions and earnings slips | Sections 11 to 13 plus the two Director General determinations, which Sections 12(1)(c) and 13(2) depend on | Sections 11, 12 and 13 present (3 records, all checked in the sample). Determinations: **0 records**, not ingested | Detailed questions on slip contents or allowed deductions cannot be grounded; the system should answer "not enough information" (FR4) until they are added |
| BM-speaking workers | BM text of the Act and BM page of P.U.(A) 143/2026 | **0 of 138** records in BM; all are English | BM questions must match English text; possible lower retrieval quality for BM users (RAI1) |

Limit: coverage was measured on the prepared data only. How well retrieval actually works for each category is **N.V.** until the Topic 5 retrieval tests.

---

## 5. Bias Assessment

**Type:** pipeline induced representation bias (language).

**Reasoning:** In Topic 3, only English pages were prepared (S01 English and page 3 of S02) to keep one language per record. This means **0 of 138 records are in BM**, even though the Act and regulation are officially published in BM and many riders are more comfortable in BM. When a rider asks "akaun kena suspend 14 hari, boleh claim tak?", retrieval must match BM words to English legal text. This is an **inferred risk**: BM questions could retrieve the wrong section more often, so BM users would get worse or uncited answers. That would break RAI1 (BM and English quality gap of 10 points or less). It is not proven unfairness yet, because retrieval has not been built.

**Control:** ingest Akta 872 (BM) and page 2 of P.U.(A) 143/2026 with the same section aware pipeline, link each BM section to its English section by number, and use the parallel BM and English test set from Week 2 to report scores separately per language.

---

## 6. Privacy, Rights and Governance

| Question | Finding |
|---|---|
| Provenance and version | S01 and S02 from the KESUMA Act 872 portal, URLs and SHA-256 recorded in `pipeline_manifest.json` and `data/week3_manifest.json`. Versions: gazette 31 Dec 2025 (Act) and 30 Mar 2026 (regulations). Re-download on 23 Nov 2026 gave identical checksums. |
| Rights and permissions | Public official documents, free to download. Act page 2: "All rights reserved ... without the prior permission of Percetakan Nasional Malaysia Berhad". Permission to republish the full text: **N.V.** (not requested). Use for study and processing is reasonable; public sharing is restricted. |
| Privacy and sensitive data | Observed: 0 matches for IC numbers, email addresses or Malaysian phone numbers across all 138 records. The sources are laws, not personal data. The only names (the Minister's signature in S02) were removed in Topic 3 and are not needed. Future risk: users may type personal details into questions (handled by RAI3 in the application, not this dataset). |
| Consent or collection basis | Not applicable: no personal data is collected. The basis for use is that these are public laws published for the public. |
| Ongoing maintenance | I am responsible for the data. Revalidation is triggered by a changed SHA-256, a new document on the KESUMA portal, or an amendment gazetted. Revalidation means rerunning the Week 3 notebook and `evaluation/week4_audit_checks.py`. |

**Safeguards in place:** full prepared text and raw PDFs are git-ignored; GitHub holds only evidence files (IDs, citations, pages, SHA-256 and an 80 character preview). **Required action:** keep this rule for all future data, including the BM Act.

---

## 7. Mitigation and Impact on Requirements

| Priority | Action | Who and when | Requirements affected | Remaining risk |
|---|---|---|---|---|
| 1 | Fix the heading matcher so small wording differences ("Procedure" vs "Procedures") are handled, record pages per piece instead of per section, and add rule **V3**: no record may end with the heading of another section. Rerun V1 to V3. | Me, before retrieval work in Topic 5 | FR2, NFR2, RAI4 | Other unusual layouts may still need manual review |
| 2 | Ingest Akta 872 (BM), P.U.(A) 143/2026 page 2, the two Director General determinations and P.U.(A) 146/2026, then repeat this audit for the new records. | Me, before the evaluation stage (language parity and pilot area 2 tests) | FR1, NFR1, FR4, RAI1 | BM retrieval quality is still unknown until tested |

Other residual risks: amendments outside the portal (N.V.); the FAQ (S03) is still not prepared.

---

## 8. Quality-Gate Decision

**Decision: GO WITH CONDITIONS** for the audited English records of Act 872 and P.U.(A) 143/2026, for use in the next stage (building and testing retrieval for the four pilot areas).

**Evidence:**

1. V1 and V2 passed on all 138 records, and all 112 sections with official titles are present, so citations (FR2) and legal text (FR1) are supported for English questions.
2. Sources are current and traceable: checksums unchanged since Week 3, the same documents on the portal, and no personal data found.
3. Only one content defect was found (S01-37-01), and it does not change the citation.

**Conditions:**

1. Priority action 1 (heading fix, per piece pages, rule V3) is done before retrieval results are reported.
2. Priority action 2 (BM and missing KESUMA documents) is done before evaluating RAI1 or pilot area 2 detail questions. Until then, the system must answer "not enough information" for those questions.

**Not covered by this GO:** BM questions and earnings slip or deduction details, which stay on **HOLD** until the new documents are ingested and audited.

**Trigger for re-review:** any source checksum change, a new KESUMA document or amendment, or a V1, V2 or V3 failure after the fixes.

---

## Appendix A: Audit Evidence Summary

Output of `evaluation/week4_audit_checks.py` and supplementary checks, run on 23 Nov 2026 against the rebuilt Part C output.

| Check | Result |
|---|---|
| Population | 138 records (134 S01, 4 S02), sizes 70 to 1,194 characters |
| V1 failures | 0 |
| V2 failures | 0 |
| Records with 100% unbroken 8 word phrase match | 108 of 138 (lowest: S01-37-01, S01-54-01; S01-54-01 is a page break, S01-37-01 is the defect) |
| Duplicate IDs / identical texts | 0 / 1 pair (S01-75-02, S01-102-02, valid exception) |
| Multi piece records listing whole section pages | 30 of 34 |
| Personal data pattern matches | 0 |
| Language | en 138, ms 0 |
| Records ending with a stray heading | 1 (S01-37-01) |

**Manual sample (17 records):** S01-14-01, S01-14-02, S01-14-03, S01-11-01, S01-12-01, S01-13-01, S01-17-01, S01-18-01, S01-19-01, S01-33-01, S01-83-01, S01-83-02, S02-2-01, S01-2-01, S01-42-03, S01-Schedule-01, S01-Preamble-01. All passed V1 and V2. For each, the start and end of the text were compared with the source page; differences found are those listed in Sections 2 and 4.
