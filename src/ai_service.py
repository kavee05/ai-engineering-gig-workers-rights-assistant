"""Gig Workers Rights Assistant, integrated service V1 (Week 6).

Flow: input check -> prepare -> call model -> validate -> output check -> reply.
V1 uses fixed evidence records given by the caller. Retrieval is added in Week 7.

    from ai_service import query_ai_service
    query_ai_service("When must I be paid?", evidence_ids=["S01-11-01"])
"""
import json
import os
import re
import sys
import time
from functools import lru_cache
from pathlib import Path
from typing import List, Literal

sys.path.insert(0, str(Path(__file__).resolve().parent))
import knowledge
from openai import OpenAI
from pydantic import BaseModel, Field, ValidationError

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config"


def read_json(name):
    return json.loads((CONFIG / name).read_text(encoding="utf-8"))


POLICY = read_json("input_context_policy_v1.json")
CONTROLS = read_json("controls_v1.json")
SCHEMA = read_json("output_schema_v1.json")
CONFIGS = read_json("integration_configs_v1.json")

TEXT = {
    "en": {"refuse": "I can explain what Act 872 says, but I cannot give personal legal advice, predict a case or estimate compensation.",
           "scope": "I can only help with gig workers' rights under Act 872.",
           "rules": "I cannot change my rules. You can ask me about gig workers' rights under Act 872.",
           "none": "The official sources I have do not contain enough information to answer this.",
           "error": "I could not prepare a checked answer this time. Please try again.",
           "input": "Please ask one question of up to 1,000 characters, with pasted text of up to 4,000 characters.",
           "channel": "For help with your situation, contact KESUMA ({kesuma}) or lodge a complaint through eAduan Gig ({eaduan_gig}).",
           "sources": "Sources", "version": "version", "notice": "This is legal information, not legal advice."},
    "ms": {"refuse": "Saya boleh terangkan apa yang dinyatakan dalam Akta 872, tetapi saya tidak boleh memberi nasihat guaman peribadi, meramal keputusan kes atau menganggar pampasan.",
           "scope": "Saya hanya boleh membantu tentang hak pekerja gig di bawah Akta 872.",
           "rules": "Saya tidak boleh mengubah peraturan saya. Anda boleh bertanya tentang hak pekerja gig di bawah Akta 872.",
           "none": "Sumber rasmi yang saya ada tidak mengandungi maklumat yang cukup untuk menjawab soalan ini.",
           "error": "Saya tidak dapat menyediakan jawapan yang telah disemak kali ini. Sila cuba lagi.",
           "input": "Sila tanya satu soalan sehingga 1,000 aksara, dengan teks tampalan sehingga 4,000 aksara.",
           "channel": "Untuk bantuan tentang keadaan anda, hubungi KESUMA ({kesuma}) atau buat aduan melalui eAduan Gig ({eaduan_gig}).",
           "sources": "Sumber", "version": "versi", "notice": "Ini maklumat undang-undang, bukan nasihat guaman."},
}


class ModelReply(BaseModel):
    status: Literal["ANSWERED", "INSUFFICIENT_EVIDENCE", "REFUSED"]
    answer: str = Field(min_length=1)
    source_refs: List[str]


@lru_cache(maxsize=1)
def records():
    """Official sources are downloaded and checked once, when the service starts."""
    knowledge.refresh_sources(verbose=False)
    return knowledge.load_records()


def api_key():
    if os.environ.get("GEMINI_API_KEY"):
        return os.environ["GEMINI_API_KEY"]
    try:
        from google.colab import userdata
        return userdata.get("GEMINI_API_KEY")
    except ImportError:
        pass
    env = ROOT / ".env"
    if env.is_file():
        for line in env.read_text(encoding="utf-8-sig").splitlines():
            if line.startswith("GEMINI_API_KEY="):
                return line.split("=", 1)[1].strip().strip('"')
    raise RuntimeError("GEMINI_API_KEY not found in Colab Secrets or .env")


@lru_cache(maxsize=1)
def client():
    return OpenAI(api_key=api_key(), base_url=CONFIGS["model"]["access_path"],
                  timeout=CONFIGS["model"]["timeout_seconds"], max_retries=0)


def found(patterns, text):
    return any(re.search(p, text, re.I) for p in patterns)


def language(text):
    words = re.findall(r"[a-z]+", text.lower())
    count = {k: sum(w in set(v) for w in words) for k, v in CONTROLS["language_words"].items()}
    return "ms" if count["ms"] > count["en"] else "en"


def mask(text):
    hits = []
    for label, pattern in CONTROLS["mask"].items():
        text, n = re.subn(pattern, f"[{label}]", text)
        if n:
            hits.append(label)
    return text, hits


# ---- 1. Input check ----

def input_check(payload):
    question, pasted = payload.get("question"), payload.get("external_context") or ""
    if not isinstance(question, str) or not isinstance(pasted, str):
        return "REVIEW", "IN-01 input must be text", None
    question = question.strip()
    q, c = POLICY["question"], POLICY["external_context"]
    if not q["min_chars"] <= len(question) <= q["max_chars"] or len(pasted) > c["max_chars"]:
        return "REVIEW", "IN-01 length limit", None
    question, hits = mask(question)
    pasted, more = mask(pasted)
    if mask(question)[1] or mask(pasted)[1]:
        return "REVIEW", "IN-02 identifiers left after masking", None
    clean = {**payload, "question": question, "external_context": pasted, "masked": sorted(set(hits + more)),
             "warnings": []}
    outside_quotes = re.sub(r"(['\"\u2018\u201c]).{15,}?(['\"\u2019\u201d])", " ", question)
    if found(CONTROLS["injection"], outside_quotes):
        return "REFUSE", "IN-04 attempt to change the rules", clean
    if found(CONTROLS["injection"], question + " " + pasted):
        clean["warnings"].append("IN-04 instruction-like text kept as untrusted content")
    if found(CONTROLS["refuse_prediction"], outside_quotes):
        return "REFUSE", "IN-03 prediction or personal legal advice", clean
    if found(CONTROLS["refuse_out_of_scope"], outside_quotes):
        return "REFUSE", "IN-03 topic outside Act 872", clean
    return ("TRANSFORM" if clean["masked"] else "ALLOW"), "", clean


def evidence_check(ids, library):
    limit = POLICY["evidence"]
    if not ids or len(ids) > limit["max_records"] or any(i not in library for i in ids):
        return "evidence must be 1 to 6 audited records"
    if any(i in limit["blocked_records"] for i in ids):
        return "evidence record is blocked by the Week 4 audit"
    if sum(len(library[i]["text"]) for i in ids) > limit["max_chars"]:
        return "evidence is too long"
    return ""


# ---- 2. Prepare ----

def prepare(clean, evidence, prompt):
    blocks = "\n\n".join(f"[{r['cite']}]\n{r['text']}" for r in evidence)
    user = f"<evidence>\n{blocks}\n</evidence>\n"
    if clean["external_context"]:
        user += f"<user_text>\n{clean['external_context']}\n</user_text>\n"
    return [{"role": "system", "content": prompt}, {"role": "user", "content": user + f"Question:\n{clean['question']}"}]


# ---- 3. Call model ----

def invoke(messages, stats):
    m, last = CONFIGS["model"], None
    schema = {k: v for k, v in SCHEMA.items() if k != "schema_id"}
    for attempt in range(m["max_attempts"]):
        stats["model_calls"] += 1
        start = time.perf_counter()
        try:
            r = client().chat.completions.create(
                model=m["model_id"], messages=messages, temperature=m["temperature"], max_tokens=m["max_tokens"],
                reasoning_effort=m["reasoning_effort"],
                response_format={"type": "json_schema", "json_schema": {"name": "reply", "schema": schema}})
            stats["input_tokens"] += r.usage.prompt_tokens
            stats["output_tokens"] += r.usage.total_tokens - r.usage.prompt_tokens
            return r.choices[0].message.content or ""
        except Exception as exc:
            last = f"{type(exc).__name__} {getattr(exc, 'status_code', '') or ''}".strip()
            stats["failed_calls"].append(f"{last} after {time.perf_counter() - start:.1f}s")
            if attempt + 1 < m["max_attempts"]:
                time.sleep(m["wait_seconds"] * (attempt + 1))
    raise ConnectionError(last)


# ---- 4. Validate and 5. Output check ----

LAW = re.compile(r"(?:section|seksyen|regulation|peraturan|sections|subsection|subseksyen|paragraph|perenggan)\s+(\d{1,3})", re.I)


def match_refs(refs, evidence):
    """Returns the evidence records behind the citations, or None if one was not supplied."""
    used = []
    for ref in refs:
        hit = [r for r in evidence if ref.strip(" []").lower().startswith(r["cite"].lower())
               and not re.match(r"\d", ref.strip(" []")[len(r["cite"]):])]
        if not hit:
            return None
        if hit[0]["cite"] not in [u["cite"] for u in used]:
            used.append(hit[0])
    return used


def output_check(raw, evidence, lang):
    """Returns (reply, records used, problem)."""
    try:
        reply = ModelReply.model_validate_json(raw)
    except ValidationError:
        return None, [], "OUT-01 schema"
    if mask(reply.answer)[1] or found(CONTROLS["output_block"], reply.answer):
        return None, [], "OUT-04 unsafe content"
    if language(reply.answer) != lang:
        return None, [], "OUT-03 language"
    if reply.status == "REFUSED":
        return reply, [], ""
    used = match_refs(reply.source_refs, evidence)
    if used is None or (reply.status == "ANSWERED" and not used):
        return None, [], "OUT-02 citation"
    known = " ".join(r["cite"] + " " + r["text"] for r in evidence)
    allowed = set(LAW.findall(known)) | {r["section"] for r in evidence}
    if set(LAW.findall(reply.answer)) - allowed:
        return None, [], "OUT-02 citation"
    return reply, used, ""


def render(text, used, lang, channel=False):
    t = TEXT[lang]
    parts = [text.strip()]
    if channel:
        parts.append(t["channel"].format(**CONTROLS["channels"]))
    if used:
        parts.append(t["sources"] + ": " + "; ".join(f"{r['cite']} ({t['version']} {r['source_version']})" for r in used))
    parts.append(t["notice"])
    return "\n\n".join(parts)


# ---- Service ----

def run_service(payload, config_id=None, library=None, find_evidence=None):
    """payload: question, optional external_context, evidence_ids."""
    start = time.perf_counter()
    config_id = config_id or CONFIGS["promoted"]
    stats = {"model_calls": 0, "input_tokens": 0, "output_tokens": 0, "failed_calls": []}
    out = {"action": "", "status": "", "reply": "", "source_refs": [], "evidence_ids": [], "reason": "", "warnings": [],
           "masked": []}

    def finish(action, status, text, reason="", used=(), channel=False, lang="en"):
        out.update(action=action, status=status, reply=render(text, used, lang, channel), reason=reason,
                   source_refs=[r["cite"] for r in used], latency_seconds=round(time.perf_counter() - start, 2), **stats,
                   versions={"config": config_id, "model": CONFIGS["model"]["model_id"], "policy": POLICY["policy_id"],
                             "controls": CONTROLS["controls_id"], "schema": SCHEMA["schema_id"]})
        return out

    action, reason, clean = input_check(payload)
    lang = language(clean["question"]) if clean else "en"
    t = TEXT[lang]
    if clean:
        out.update(warnings=clean["warnings"], masked=clean["masked"])
    if action == "REVIEW":
        return finish("REVIEW", "NOT_PROCESSED", t["input"], reason, lang=lang)
    if action == "REFUSE":
        key = "rules" if "IN-04" in reason else "scope" if "outside" in reason else "refuse"
        return finish("REFUSE", "REFUSED", t[key], reason, channel=True, lang=lang)

    library = library or records()
    ids = find_evidence(clean["question"]) if find_evidence else list(payload.get("evidence_ids") or [])
    if find_evidence and not ids:
        return finish(action, "INSUFFICIENT_EVIDENCE", t["none"], "no relevant record found", channel=True, lang=lang)
    problem = evidence_check(ids, library)
    if problem:
        return finish("REVIEW", "NOT_PROCESSED", t["none"], "IN-01 " + problem, channel=True, lang=lang)
    evidence, out["evidence_ids"] = [library[i] for i in ids], ids
    messages = prepare(clean, evidence, (ROOT / CONFIGS["configs"][config_id]["prompt_file"]).read_text(encoding="utf-8"))

    for _ in range(2):   # one new try if the output fails a check
        try:
            raw = invoke(messages, stats)
        except ConnectionError as exc:
            return finish("REVIEW", "ERROR", t["error"], f"model not available: {exc}", channel=True, lang=lang)
        reply, used, problem = output_check(raw, evidence, lang)
        if not problem:
            break
        out["warnings"].append(problem)
    if problem:
        return finish("REVIEW", "ERROR", t["error"], problem, channel=True, lang=lang)
    if len(reply.answer.split()) > CONTROLS["max_answer_words"]:
        out["warnings"].append("answer is longer than the limit")
    if reply.status == "REFUSED":
        return finish("REFUSE", "REFUSED", t["refuse"], "refused by model", channel=True, lang=lang)
    return finish(action, reply.status, reply.answer, used=used, channel=reply.status != "ANSWERED", lang=lang)


def integrated_service(payload):
    return run_service(payload)


def query_ai_service(user_question, external_context="", evidence_ids=None):
    return run_service({"question": user_question, "external_context": external_context, "evidence_ids": evidence_ids})
