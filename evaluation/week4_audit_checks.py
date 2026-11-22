# Week 4 data quality checks on the Topic 3 Part C output.
# Run the Week 3 notebook first, then: python evaluation/week4_audit_checks.py week3_project/data
import json
import re
import sys
from collections import Counter
from pathlib import Path

from pypdf import PdfReader

DATA = Path(sys.argv[1])
OUTPUT = DATA / "pipeline_v1" / "documents" / "prepared_text.jsonl"
records = [json.loads(line) for line in OUTPUT.read_text(encoding="utf-8").splitlines() if line.strip()]
raw_pages = {name: [p.extract_text() or "" for p in PdfReader(str(DATA / "raw" / name)).pages]
             for name in ("act872_en.pdf", "pua143_2026.pdf")}

QUOTES = {0x201C: '"', 0x201D: '"', 0x2018: "'", 0x2019: "'"}


def words(text):
    return re.findall(r"[a-z0-9]+", text.translate(QUOTES).lower())


def body(record):
    return record["text"].split("\n", 1)[1]


def is_subsequence(needle, haystack):
    it = iter(haystack)
    return all(w in it for w in needle)


def toc_titles():
    titles, current = {}, None
    skip = re.compile(r"^(\d+|Section|Schedule|Part\s+[IVX]+|[A-Z ,'&]+|.*Laws of Malaysia.*|Gig Workers\s+\d+)$")
    text = "\n".join(raw_pages["act872_en.pdf"][i] for i in range(2, 8)).translate(QUOTES)
    for ln in text.split("\n"):
        ln = re.sub(r"\s+", " ", ln).strip()
        m = re.match(r"^(\d{1,3})\.\s+(.*)$", ln)
        if m:
            current = int(m.group(1))
            titles[current] = m.group(2).strip()
        elif current and ln and not skip.match(ln):
            titles[current] += " " + ln
    return titles


TITLES = toc_titles()
REG_SECTIONS = {"Preamble", "1", "2", "3"}


def v1(record):
    problems = []
    sid, sec = record["source_id"], record["section"]
    if not record.get("cite", "").strip():
        problems.append("empty cite")
    if sid == "S01":
        if sec.isdigit():
            if not 1 <= int(sec) <= 112:
                problems.append("section out of range")
            elif record["title"] != TITLES[int(sec)]:
                problems.append("title differs from Arrangement of Sections")
            elif record["cite"] != f"Act 872, Section {sec}":
                problems.append("cite does not match section")
        elif sec not in ("Preamble", "Schedule"):
            problems.append("unknown section label")
    elif sec not in REG_SECTIONS:
        problems.append("unknown regulation label")
    pages = record.get("pages") or []
    n_pages = len(raw_pages[record["source"]])
    if not pages or not all(1 <= p <= n_pages for p in pages):
        problems.append("pages missing or out of range")
    elif sec.isdigit() and record["piece"] == 1:
        first = raw_pages[record["source"]][pages[0] - 1]
        if not re.search(rf"(^|\n)\s*{sec}\.\s", first):
            problems.append(f"section number not found on page {pages[0]}")
    return problems


def v2(record):
    source = words("\n".join(raw_pages[record["source"]][p - 1] for p in record["pages"]))
    return [] if is_subsequence(words(body(record)), source) else ["text not found in order on listed pages"]


report = {"population": len(records)}
report["v1_fail"] = {r["record_id"]: v1(r) for r in records if v1(r)}
report["v2_fail"] = {r["record_id"]: v2(r) for r in records if v2(r)}

SAMPLE = ["S01-14-01", "S01-14-02", "S01-14-03", "S01-11-01", "S01-12-01", "S01-13-01", "S01-17-01",
          "S01-18-01", "S01-19-01", "S01-33-01", "S01-83-01", "S01-83-02", "S02-2-01", "S01-2-01",
          "S01-42-03", "S01-Schedule-01", "S01-Preamble-01"]
by_id = {r["record_id"]: r for r in records}
sample_rows = []
for rid in SAMPLE:
    r = by_id[rid]
    on_pages = [p for p in r["pages"] if is_subsequence(words(body(r))[:12], words(raw_pages[r["source"]][p - 1]))
                or is_subsequence(words(body(r))[-12:], words(raw_pages[r["source"]][p - 1]))]
    sample_rows.append({"id": rid, "cite": r["cite"], "pages": r["pages"], "chars": r["char_count"],
                        "v1": v1(r) or "pass", "v2": v2(r) or "pass", "pages_with_start_or_end": on_pages,
                        "starts": body(r)[:60]})
report["sample"] = sample_rows


def subsections(sec):
    text = " ".join(body(r) for r in records if r["source_id"] == "S01" and r["section"] == sec)
    return sorted({int(n) for n in re.findall(r"(?:^|\s)\((\d+)\)\s", text)})


report["subsection_continuity"] = {s: subsections(s) for s in ("11", "12", "13", "14", "17", "18", "19", "83")}

multi = [r for r in records if r["pieces"] > 1]
report["multi_piece_records"] = len(multi)
report["pages_listed_per_section_not_piece"] = sum(1 for r in multi if len(r["pages"]) > 1)

texts = Counter(body(r) for r in records)
report["exact_duplicate_texts"] = sum(c - 1 for c in texts.values() if c > 1)
report["duplicate_ids"] = len(records) - len({r["record_id"] for r in records})
sched = body(by_id["S01-Schedule-01"])
report["schedule_repeated_header_rows"] = sched.count("(1) No.")
reg = " ".join(body(r) for r in records if r["source_id"] == "S02")
report["s02_split_words"] = re.findall(r"\b(?:t he|purpose s|p eratusan|Social Security \))", reg) + \
    re.findall(r"\( Social", reg)

pii = re.compile(r"\b\d{6}-\d{2}-\d{4}\b|[\w.+-]+@[\w-]+\.\w+|\b01\d-?\d{7,8}\b")
report["pii_pattern_hits"] = [r["record_id"] for r in records if pii.search(r["text"])]
report["languages"] = dict(Counter(r["language"] for r in records))
areas = {"1 deactivation (s14)": ["14"], "2 earnings (s11 to 13)": ["11", "12", "13"],
         "3 disputes (s17 to 19, Part V s24 to 45)": [str(n) for n in list(range(17, 20)) + list(range(24, 46))],
         "4 social security (Part VIII s78 to 94)": [str(n) for n in range(78, 95)]}
report["pilot_area_records"] = {a: sum(1 for r in records if r["source_id"] == "S01" and r["section"] in s)
                                for a, s in areas.items()}
report["pilot_area_records"]["4 social security (P.U.(A) 143/2026)"] = sum(1 for r in records if r["source_id"] == "S02")
report["sizes"] = {"min": min(r["char_count"] for r in records), "max": max(r["char_count"] for r in records)}

print(json.dumps(report, indent=2, ensure_ascii=False))
