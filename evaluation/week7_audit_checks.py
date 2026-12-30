# Week 7 audit of the V2 records: rules V1 and V2 from Week 4, and the new rule V3.
# Usage: python evaluation/week7_audit_checks.py          (saves the evidence file and manifest)
import json
import re
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import knowledge as v1
import knowledge_v2 as k

config = k.read_sources()
sources = {s["source_id"]: s for s in config["sources"]}
raw = {f: v1._read_pdf(f)[0] for f in config["files"]}
records = k.build_records()


def words(text):
    return re.findall(r"[^\W_]+", v1._quotes(text).lower())


def body(r):
    return r["text"].split("\n", 1)[1]


def in_order(needle, haystack):
    it = iter(haystack)
    return all(w in it for w in needle)


def rule1(r):   # citation, title and page
    s, out = sources[r["source_id"]], []
    titles = s.get("titles") or k._toc(raw[s["file"]], *s["toc_pages"])
    if r["section"] in titles:
        if r["cite"] != f"{s['cite']}, {s['unit']} {r['section']}" or r["title"] != titles[r["section"]]:
            out.append("cite or title does not match")
        if r["piece"] == 1 and not re.search(rf"(^|\n)\s*{r['section']}\.\s", raw[s["file"]][r["pages"][0] - 1]):
            out.append("number not found on the first page")
    elif r["section"] not in ("Preamble", "Schedule"):
        out.append("unknown section")
    return out


def rule2(r):   # text is on the listed pages, in order
    s = sources[r["source_id"]]
    pages = [raw[s["file"]][p - 1] for p in r["pages"]]
    for wrong, right in s.get("repairs", {}).items():
        pages = [re.sub(r"\s+".join(map(re.escape, wrong.split())), right, p) for p in pages]
    return [] if in_order(words(body(r)), words("\n".join(pages))) else ["text not on the listed pages"]


def rule3(r, following):   # no heading of the next section or Part at the end, and a complete last sentence
    out, tail = [], body(r).split()
    if following and following["source_id"] == r["source_id"] and following["section"] != r["section"]:
        n = len(following["title"].split())
        if any(m > 1 and k.heading_score(" ".join(tail[-m:]), following["title"]) >= 0.9 for m in (n - 1, n, n + 1)):
            out.append("ends with the next heading")
    if len(tail) > 2 and all(w.isupper() for w in tail[-3:]) and r["section"] != "Schedule":
        out.append("ends with a Part title")
    if r["section"] != "Schedule" and not re.search(r"([.;:,\u2014]|\b(and|or|dan|atau))$", body(r)):
        out.append("last sentence looks cut")
    return out


report = {"records": len(records), "by_source": dict(Counter(r["source_id"] for r in records)),
          "by_language": dict(Counter(r["language"] for r in records))}
report["V1_fail"] = {r["record_id"]: rule1(r) for r in records if rule1(r)}
report["V2_fail"] = {r["record_id"]: rule2(r) for r in records if rule2(r)}
report["V3_fail"] = {r["record_id"]: rule3(r, n) for r, n in zip(records, records[1:] + [None]) if rule3(r, n)}
report["duplicate_ids"] = len(records) - len({r["record_id"] for r in records})
report["sizes"] = [min(len(r["text"]) for r in records), max(len(r["text"]) for r in records)]
report["personal_data"] = [r["record_id"] for r in records
                           if re.search(r"\b\d{6}-\d{2}-\d{4}\b|[\w.+-]+@[\w-]+\.\w+|\b01\d-?\d{7,8}\b", r["text"])]
units = {g: {(r["language"], r["section"]) for r in records if r["group"] == g} for g in ("act", "pua143", "pua146")}
report["units_without_a_BM_or_EN_pair"] = {g: sorted({s for l, s in u if ("en", s) not in u or ("ms", s) not in u}) for g, u in units.items()}
old = v1.load_records()
new = {r["record_id"]: r for r in records}
report["changed_from_records_v1"] = {i: [len(old[i]["text"]), len(new[i]["text"])] for i in old if old[i]["text"] != new[i]["text"]}
report["pages_corrected"] = sum(old[i]["pages"] != new[i]["pages"] for i in old)
ok = not (report["V1_fail"] or report["V2_fail"] or report["V3_fail"] or report["duplicate_ids"] or report["personal_data"])
report["result"] = "PASS" if ok else "FAIL"
print(json.dumps(report, indent=1, ensure_ascii=False))

if ok:
    k.EVIDENCE.parent.mkdir(parents=True, exist_ok=True)
    keep = ("record_id", "source_id", "language", "group", "cite", "section", "title", "part", "piece", "pieces", "pages", "source_version")
    with k.EVIDENCE.open("w", encoding="utf-8", newline="\n") as f:
        for r in records:
            f.write(json.dumps({**{x: r[x] for x in keep}, "char_count": len(r["text"]),
                                "text_sha256": v1.sha256(r["text"].encode("utf-8")), "preview": body(r)[:80]}, ensure_ascii=False) + "\n")
    manifest = {"records_version": config["records_version"], "parent": "week3-v1 (138 records)",
                "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "records": len(records), "by_source": report["by_source"], "by_language": report["by_language"],
                "files": config["files"], "source_list": "config/sources_v2.json",
                "evidence": k.EVIDENCE.relative_to(ROOT).as_posix(),
                "note": "Full text is not on GitHub. It is rebuilt from the official PDFs and checked against text_sha256.",
                "audit": report}
    (k.EVIDENCE.parent / "pipeline_manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
