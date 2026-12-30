"""Official sources and records for V2 (Week 7).

Changes from knowledge.py: Week 4 fixes (heading match, pages per piece), the BM Act,
P.U.(A) 143 and 146/2026 in both languages and two Director General determinations.
Sources are listed in config/sources_v2.json, so a new document is added there.

Check the sources: python src/knowledge_v2.py
"""
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from difflib import SequenceMatcher
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import knowledge as v1
from knowledge import RAW, ROOT, UPDATES, SourceError, download, sha256

SOURCES = ROOT / "config" / "sources_v2.json"
CHECK_LOG = ROOT / "data" / "source_check_log_v2.json"
EVIDENCE = ROOT / "data" / "pipeline_v2" / "documents" / "prepared_text.evidence.jsonl"


def read_sources(path=SOURCES):
    return json.loads(Path(path).read_text(encoding="utf-8"))


# ---- Download and check ----

def _check_file(item, upload):
    name, info = item
    target, audited = RAW / name, info["sha256"]
    entry = {"file": name, "url": info["url"], "audited_sha256": audited,
             "checked_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    try:
        data, modified = download(info["url"])
        digest = sha256(data)
        entry.update(site="reached", live_sha256=digest, last_modified=modified)
        if digest == audited:
            target.write_bytes(data)
            entry.update(status="UNCHANGED", used="live download")
        else:
            UPDATES.mkdir(parents=True, exist_ok=True)
            new = UPDATES / f"{target.stem}_{digest[:8]}.pdf"
            new.write_bytes(data)
            entry.update(status="CHANGED, RE-AUDIT NEEDED", saved_as=new.relative_to(ROOT).as_posix())
    except SourceError as exc:
        entry.update(site=f"not reachable ({exc})", status="NOT CHECKED")
    if "used" not in entry:
        if not target.is_file() and upload:
            data = upload(name, info["url"])
            if data:
                target.write_bytes(data)
        good = target.is_file() and sha256(target.read_bytes()) == audited
        entry["used"] = "local audited copy" if good else "none"
    return entry


def refresh_sources(upload=None, verbose=True, path=SOURCES):
    """Official link first. Only a file with the audited SHA-256 is ever used."""
    RAW.mkdir(parents=True, exist_ok=True)
    files = read_sources(path)["files"].items()
    with ThreadPoolExecutor(1 if upload else 4) as pool:
        log = list(pool.map(lambda item: _check_file(item, upload), files))
    if verbose:
        for e in log:
            print(f"{e['file']} | site: {e['site']} | {e['status']} | used: {e['used']}")
    if Path(path) == SOURCES:
        CHECK_LOG.write_text(json.dumps(log, indent=2), encoding="utf-8")
    missing = [e["file"] for e in log if e["used"] == "none"]
    if missing:
        raise SourceError(f"No audited copy available for: {', '.join(missing)}")
    return log


# ---- Records ----

def heading_score(a, b):
    """Week 4 fix: a score instead of an exact match, for cases like Procedure and Procedures."""
    a, b = (re.sub(r"[^a-z0-9]+", " ", x.lower()).strip() for x in (a or "", b or ""))
    return SequenceMatcher(None, a, b).ratio() if a and b else 0.0


def _toc(pages, first, last):
    skip = re.compile(r"^(\d+|Section|Seksyen|Schedule|Jadual|(Part|Bahagian)\s+[IVX]+|[A-Z ,'&-]+|.*Laws of Malaysia.*"
                      r"|.*Undang-Undang Malaysia.*|Gig Workers\s+\d+|Pekerja Gig\s*\d*|(?i:Akta 872))$")
    titles, current = {}, None
    for ln in "\n".join(v1._quotes(pages[i - 1]) for i in range(first, last + 1)).split("\n"):
        ln = re.sub(r"\s+", " ", ln).strip()
        m = re.match(r"^(\d{1,3})\.\s+(.*)$", ln)
        if m:
            current = m.group(1)
            titles[current] = m.group(2).strip()
        elif current and ln and not skip.match(ln):
            titles[current] += " " + ln
    return titles


def _split(lines, src, titles):
    marks = src.get("marks") or [str(n) for n in range(1, src["units"] + 1)]
    blocks, part, pending, k, in_title = [{"section": "Preamble", "part": None, "lines": []}], None, None, 0, False
    for page, ln in lines:
        if re.match(r"^(Part|Bahagian)\s+[IVX]+$", ln):
            pending = ln
            continue
        if pending:
            part, pending, in_title = f"{pending} {ln}", None, True
            continue
        if in_title and ln == ln.upper() and re.match(r"[A-Z]", ln):   # Part titles on two lines
            part += " " + ln
            continue
        in_title = False
        if k < len(marks) and re.match(rf"^{marks[k]}\.\s", ln):
            blocks.append({"section": marks[k], "part": part, "lines": []})
            k += 1
        elif src.get("schedule") and ln.upper() == src["schedule"] and k == len(marks):
            blocks.append({"section": "Schedule", "part": None, "lines": []})
            continue
        blocks[-1]["lines"].append((page, ln))
    if k != len(marks):
        raise SourceError(f"{src['source_id']}: expected {len(marks)} units, found {k}")
    if not src.get("keep_titles"):
        for block, following in zip(blocks, blocks[1:]):
            body = block["lines"]
            scores = {n: heading_score(" ".join(x for _, x in body[-n:]), titles.get(following["section"]))
                      for n in (1, 2, 3, 4) if len(body) > n}
            best = max(scores, key=scores.get, default=0)
            if best and scores[best] >= 0.9:
                del body[-best:]
    return [b for b in blocks if b["lines"]]


def build_source(src, max_chars=v1.MAX_CHARS):
    pages, version = v1._read_pdf(src["file"])
    for wrong, right in src.get("repairs", {}).items():
        pages = [re.sub(r"\s+".join(map(re.escape, wrong.split())), right, p) for p in pages]
    lines = v1._clean_lines(pages, src["start"], [re.compile(h) for h in src.get("headers", [])],
                            src.get("title_block"), src.get("pages"))
    if src.get("end"):
        stop = next((i for i, (_, ln) in enumerate(lines) if re.match(src["end"], ln)), len(lines))
        lines = lines[:stop]
    titles = src.get("titles") or _toc(pages, *src["toc_pages"])
    records = []
    for b in _split(lines, src, titles):
        pieces = v1._pack(v1._units([ln for _, ln in b["lines"]]), max_chars)
        where = [page for page, ln in b["lines"] for _ in ln.split()]
        words = [w for _, ln in b["lines"] for w in ln.split()]
        if " ".join(pieces).split() != words:
            raise SourceError(f"{src['source_id']}-{b['section']}: words lost when splitting")
        numbered = b["section"] in titles
        name = f"{src['unit']} {b['section']}" if numbered else b["section"]
        title = titles.get(b["section"], b["section"])
        at = 0
        for n, piece in enumerate(pieces, 1):
            size = len(piece.split())
            head = " | ".join(x for x in (src["label"], b["part"], f"{name}: {title}" if numbered else name) if x)
            if len(pieces) > 1:
                head += f" (part {n} of {len(pieces)})" if src["language"] == "en" else f" (bahagian {n} daripada {len(pieces)})"
            records.append({"record_id": f"{src['source_id']}-{b['section']}-{n:02d}", "source_id": src["source_id"],
                            "language": src["language"], "group": src["group"], "cite": f"{src['cite']}, {name}",
                            "section": b["section"], "title": title, "part": b["part"], "piece": n, "pieces": len(pieces),
                            "pages": sorted(set(where[at:at + size])), "source_version": src.get("version") or version,
                            "text": head + "\n" + piece})
            at += size
    return records


def build_records(path=SOURCES):
    return [r for src in read_sources(path)["sources"] for r in build_source(src)]


def load_records():
    """Returns {record_id: record}. Stops if any record differs from the audited version."""
    built = {r["record_id"]: r for r in build_records()}
    audited = {}
    for line in EVIDENCE.read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        audited[row["record_id"]] = row["text_sha256"]
    bad = [k for k in set(built) | set(audited)
           if k not in built or sha256(built[k]["text"].encode("utf-8")) != audited.get(k)]
    if bad:
        raise SourceError(f"{len(bad)} records differ from the audited version: {sorted(bad)[:5]}. Use pypdf==6.21.4")
    return built


if __name__ == "__main__":
    try:
        refresh_sources()
        print(f"Records rebuilt and matched to the audited version: {len(load_records())}")
    except SourceError as exc:
        sys.exit(f"STOP: {exc}")
