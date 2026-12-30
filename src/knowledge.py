"""Official sources and prepared records for the Gig Workers Rights Assistant.

1. refresh_sources(): downloads the latest PDFs from the KESUMA portal and compares
   the SHA-256 with the audited Week 3 manifest.
2. load_records(): rebuilds the 138 section records (same rules as the Week 3 notebook)
   and checks every record against the audited evidence files.

Run on its own to check the sources: python src/knowledge.py
"""
import hashlib
import json
import re
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
UPDATES = RAW / "updates"
MANIFEST = ROOT / "data" / "week3_manifest.json"
EVIDENCE = ROOT / "data" / "processed" / "evidence"
CHECK_LOG = ROOT / "data" / "source_check_log.json"
MAX_CHARS = 1200


class SourceError(RuntimeError):
    pass


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def download(url, tries=2, timeout=30):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (student project)"})
    error = None
    for _ in range(tries):
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                data = response.read()
                if not data.startswith(b"%PDF"):
                    raise SourceError("not a PDF")
                return data, response.headers.get("Last-Modified")
        except Exception as exc:
            error = exc
    raise SourceError(f"{type(error).__name__}: {error}")


def refresh_sources(upload=None, verbose=True):
    """Official link first. Only a file with the audited SHA-256 is ever used."""
    RAW.mkdir(parents=True, exist_ok=True)
    log = []
    for rec in json.loads(MANIFEST.read_text(encoding="utf-8"))["records"]:
        name, url, audited = rec["source_filename"], rec["source_url"], rec["source_sha256"]
        target = RAW / name
        entry = {"source_id": rec["source_id"], "file": name, "url": url, "audited_sha256": audited,
                 "checked_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds")}
        try:
            data, modified = download(url)
            digest = sha256(data)
            entry.update(site="reached", bytes=len(data), live_sha256=digest, last_modified=modified)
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
        if entry.get("used") is None:
            if not target.is_file() and upload:
                uploaded = upload(name, url)
                if uploaded:
                    target.write_bytes(uploaded)
            if target.is_file() and sha256(target.read_bytes()) == audited:
                entry["used"] = "local audited copy"
            else:
                entry["used"] = "none"
        log.append(entry)
        if verbose:
            print(f"{entry['source_id']} {name} | site: {entry['site']} | {entry['status']} | used: {entry['used']}")
    CHECK_LOG.write_text(json.dumps(log, indent=2), encoding="utf-8")
    missing = [e["file"] for e in log if e["used"] == "none"]
    if missing:
        raise SourceError(f"No audited copy available for: {', '.join(missing)}")
    return log


# ---- Record preparation, same rules as notebooks/week3_pipeline.ipynb ----

ACT_HEADERS = [re.compile(r"^Gig Workers\s+\d+$"), re.compile(r"^\d+$"), re.compile(r"^Laws of Malaysia\s+Act 872$")]
TITLE_BLOCK = ["LAWS OF MALAYSIA", "Act 872", "GIG WORKERS ACT 2025"]
REG_TITLES = {1: "Citation and commencement", 2: "Percentage of contribution deduction",
              3: "Notification by platform provider"}


def _quotes(text):
    return text.translate({0x201C: '"', 0x201D: '"', 0x2018: "'", 0x2019: "'"})


def _clean_lines(pages, start_marker, headers=(), title_block=None, page_range=None):
    out, started = [], False
    for page_no, raw in enumerate(pages, 1):
        if page_range and page_no not in page_range:
            continue
        lines = [re.sub(r"\s+", " ", ln).strip() for ln in _quotes(raw).split("\n")]
        while lines and (not lines[0] or any(p.match(lines[0]) for p in headers)):
            lines.pop(0)
        if title_block and lines[-len(title_block):] == title_block:
            lines = lines[:-len(title_block)]
        if not started:
            hits = [i for i, ln in enumerate(lines) if ln.startswith(start_marker)]
            if not hits:
                continue
            started, lines = True, lines[hits[0]:]
        out.extend((page_no, ln) for ln in lines if ln)
    return out


def _toc_titles(pages, first, last):
    skip = re.compile(r"^(\d+|Section|Schedule|Part\s+[IVX]+|[A-Z ,'&]+|.*Laws of Malaysia.*|Gig Workers\s+\d+)$")
    titles, current = {}, None
    for ln in "\n".join(_quotes(pages[i - 1]) for i in range(first, last + 1)).split("\n"):
        ln = re.sub(r"\s+", " ", ln).strip()
        m = re.match(r"^(\d{1,3})\.\s+(.*)$", ln)
        if m:
            current = int(m.group(1))
            titles[current] = m.group(2).strip()
        elif current and ln and not skip.match(ln):
            titles[current] += " " + ln
    return titles


def _words(text):
    return [w for w in re.sub(r"[^a-z0-9 ]", " ", text.lower()).split() if w not in {"the", "a", "an"}]


def _split_sections(lines, n_expected, titles, unit):
    blocks = [{"section": "Preamble", "part": None, "lines": [], "pages": []}]
    part, expected, pending = None, 1, None
    for page, ln in lines:
        if re.match(r"^Part\s+[IVX]+$", ln):
            pending = ln
            continue
        if pending:
            part, pending = f"{pending} {ln}", None
            continue
        if expected <= n_expected and re.match(rf"^{expected}\.\s", ln):
            blocks.append({"section": str(expected), "part": part, "lines": [], "pages": []})
            expected += 1
        elif ln.upper() == "SCHEDULE" and expected > n_expected:
            blocks.append({"section": "Schedule", "part": "Schedule", "lines": [], "pages": []})
            continue
        blocks[-1]["lines"].append(ln)
        if page not in blocks[-1]["pages"]:
            blocks[-1]["pages"].append(page)
    for block, following in zip(blocks, blocks[1:]):
        if not following["section"].isdigit():
            continue
        target, body = _words(titles.get(int(following["section"]), "")), block["lines"]
        for k in (4, 3, 2, 1):
            if len(body) > k and _words(" ".join(body[-k:])) == target:
                del body[-k:]
                break
    for b in blocks:
        b["title"] = titles.get(int(b["section"]), "") if b["section"].isdigit() else b["section"]
        b["unit"] = unit
    if expected - 1 != n_expected:
        raise SourceError(f"Expected {n_expected} {unit.lower()}s, found {expected - 1}")
    return [b for b in blocks if b["lines"]]


def _split_long(unit, max_chars):
    for pattern in (r" (?=\([a-z]{1,4}\) )", r"(?<=;) "):
        pieces = re.split(pattern, unit)
        if len(pieces) > 1:
            return _pack(pieces, max_chars, " ")
    return [unit[i:i + max_chars] for i in range(0, len(unit), max_chars)]


def _pack(units, max_chars, joiner="\n"):
    chunks, cur = [], ""
    for u in units:
        if len(u) > max_chars:
            if cur:
                chunks.append(cur)
                cur = ""
            chunks.extend(_split_long(u, max_chars))
        elif len(cur) + len(u) + 1 <= max_chars:
            cur = f"{cur}{joiner}{u}" if cur else u
        else:
            chunks.append(cur)
            cur = u
    if cur:
        chunks.append(cur)
    return chunks


def _units(block_lines):
    units, cur = [], []
    for ln in block_lines:
        if cur and re.match(r'^(\(\d+[A-Z]?\)|"[^"]+" (means|includes))', ln):
            units.append(" ".join(cur))
            cur = []
        cur.append(ln)
    if cur:
        units.append(" ".join(cur))
    return units


def _build(blocks, sid, label, cite_prefix, version):
    records = []
    for b in blocks:
        pieces = _pack(_units(b["lines"]), MAX_CHARS)
        numbered = b["section"].isdigit()
        name = f"{b['unit']} {b['section']}"
        heading = f"{name}: {b['title']}" if numbered else b["section"]
        for k, piece in enumerate(pieces, 1):
            header = " | ".join(x for x in dict.fromkeys((label, b["part"], heading)) if x)
            if len(pieces) > 1:
                header += f" (part {k} of {len(pieces)})"
            records.append({"record_id": f"{sid}-{b['section']}-{k:02d}", "source_id": sid,
                            "cite": f"{cite_prefix}, {name if numbered else b['section']}",
                            "section": b["section"], "title": b["title"], "pages": b["pages"],
                            "source_version": version, "text": header + "\n" + piece})
    return records


def _read_pdf(name):
    reader = PdfReader(str(RAW / name))
    version = str((reader.metadata or {}).get("/publicationDate", ""))[:10]
    return [p.extract_text() or "" for p in reader.pages], version


def load_records():
    """Returns {record_id: record}. Stops if any record differs from the audited version."""
    pages, version = _read_pdf("act872_en.pdf")
    lines = _clean_lines(pages, "An Act to protect", ACT_HEADERS, TITLE_BLOCK)
    records = _build(_split_sections(lines, 112, _toc_titles(pages, 3, 8), "Section"),
                     "S01", "Act 872 Gig Workers Act 2025", "Act 872", version)
    pages, version = _read_pdf("pua143_2026.pdf")
    lines = [(p, ln) for p, ln in _clean_lines(pages, "IN exercise of", page_range={3})
             if not re.match(r"^(Made \d|\[KSM|DATO|Minister of Human)", ln)]
    records += _build(_split_sections(lines, 3, REG_TITLES, "Regulation"), "S02",
                      "P.U.(A) 143/2026 Gig Workers (Social Security) Regulations 2026", "P.U.(A) 143/2026", version)
    audited = {}
    for f in sorted(EVIDENCE.glob("*.evidence.jsonl")):
        for line in f.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            audited[row["record_id"]] = row["text_sha256"]
    built = {r["record_id"]: sha256(r["text"].encode("utf-8")) for r in records}
    if built != audited:
        bad = [k for k in set(built) | set(audited) if built.get(k) != audited.get(k)]
        raise SourceError(f"{len(bad)} records differ from the audited version: {sorted(bad)[:5]}")
    return {r["record_id"]: r for r in records}


if __name__ == "__main__":
    try:
        refresh_sources()
        print(f"Records rebuilt and matched to the audited version: {len(load_records())}")
    except SourceError as exc:
        sys.exit(f"STOP: {exc}")
