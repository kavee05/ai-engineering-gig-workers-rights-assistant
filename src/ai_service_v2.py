"""Gig Workers Rights Assistant, service V2 (Week 7).

V2 finds the evidence itself (retrieval), uses the audited BM and English records and
recovers faster from timeouts. Input checks, prompt, schema and output checks come from V1.

    from ai_service_v2 import query_ai_service
    query_ai_service("Bila syarikat kena bayar saya?")
"""
import sys
import time
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ai_service as v1
import knowledge_v2
import retrieval

CONFIG = v1.read_json("integration_configs_v2.json")
MODEL = CONFIG["model"]
PROMPT = (v1.ROOT / CONFIG["prompt_file"]).read_text(encoding="utf-8")


@lru_cache(maxsize=1)
def records():
    """Official sources are downloaded and checked once, when the service starts."""
    knowledge_v2.refresh_sources(verbose=False)
    return knowledge_v2.load_records()


@lru_cache(maxsize=4)
def retriever(method=None):
    return retrieval.Retriever(records(), v1.client(), method)


def invoke(messages, stats):
    schema, last = {k: x for k, x in v1.SCHEMA.items() if k != "schema_id"}, None
    for attempt in range(MODEL["max_attempts"]):
        stats["model_calls"] += 1
        start = time.perf_counter()
        try:
            r = v1.client().chat.completions.create(
                model=MODEL["model_id"], messages=messages, temperature=MODEL["temperature"], max_tokens=MODEL["max_tokens"],
                reasoning_effort=MODEL["reasoning_effort"], timeout=MODEL["timeout_seconds"],
                response_format={"type": "json_schema", "json_schema": {"name": "reply", "schema": schema}})
            stats["input_tokens"] += r.usage.prompt_tokens
            stats["output_tokens"] += r.usage.total_tokens - r.usage.prompt_tokens
            return r.choices[0].message.content or ""
        except Exception as exc:
            last = f"{type(exc).__name__} {getattr(exc, 'status_code', '') or ''}".strip()
            stats["failed_calls"].append(f"{last} after {time.perf_counter() - start:.1f}s")
            if attempt + 1 < MODEL["max_attempts"] and "Timeout" not in last:
                time.sleep(MODEL["wait_seconds"] * (attempt + 1))
    raise ConnectionError(last)


def run_service(payload, method=None):
    """payload: question, optional external_context."""
    start = time.perf_counter()
    stats = {"model_calls": 0, "input_tokens": 0, "output_tokens": 0, "failed_calls": []}
    out = {"action": "", "status": "", "reply": "", "source_refs": [], "evidence_ids": [], "reason": "", "warnings": [],
           "masked": [], "retrieval_seconds": 0.0}

    def finish(action, status, text, reason="", used=(), channel=False, lang="en"):
        out.update(action=action, status=status, reply=v1.render(text, used, lang, channel), reason=reason,
                   source_refs=[r["cite"] for r in used], latency_seconds=round(time.perf_counter() - start, 2), **stats,
                   versions={"service": CONFIG["configs_id"], "model": MODEL["model_id"], "prompt": CONFIG["prompt_file"],
                             "retrieval": retrieval.CONFIG["retrieval_id"], "records": retrieval.CONFIG["records_version"],
                             "controls": v1.CONTROLS["controls_id"], "schema": v1.SCHEMA["schema_id"]})
        return out

    action, reason, clean = v1.input_check(payload)
    lang = v1.language(clean["question"]) if clean else "en"
    t = v1.TEXT[lang]
    if clean:
        out.update(warnings=clean["warnings"], masked=clean["masked"])
    if action == "REVIEW":
        return finish("REVIEW", "NOT_PROCESSED", t["input"], reason, lang=lang)
    if action == "REFUSE":
        key = "rules" if "IN-04" in reason else "scope" if "outside" in reason else "refuse"
        return finish("REFUSE", "REFUSED", t[key], reason, channel=True, lang=lang)

    library, finder, before = records(), retriever(method), time.perf_counter()
    failed = len(finder.failed)
    try:
        ids = finder.search((clean["question"] + " " + clean["external_context"][:500]).strip(), lang)
    except ConnectionError as exc:
        return finish("REVIEW", "ERROR", t["error"], str(exc), channel=True, lang=lang)
    out["retrieval_seconds"] = round(time.perf_counter() - before, 2)
    out["evidence_ids"] = ids
    if len(finder.failed) > failed:
        stats["failed_calls"] += finder.failed[failed:]
        out["warnings"].append("embedding search failed, keyword search used")
    if not ids:
        return finish(action, "INSUFFICIENT_EVIDENCE", t["none"], "no relevant record found", channel=True, lang=lang)

    evidence = [library[i] for i in ids]
    messages = v1.prepare(clean, evidence, PROMPT)
    # Some documents exist in BM only, so the reply language is stated (found in test T03)
    messages[-1]["content"] += f"\n\nReply language: {'Bahasa Melayu' if lang == 'ms' else 'English'}"
    for _ in range(2):   # one new try if the output fails a check
        try:
            raw = invoke(messages, stats)
        except ConnectionError as exc:
            return finish("REVIEW", "ERROR", t["error"], f"model not available: {exc}", channel=True, lang=lang)
        reply, used, problem = v1.output_check(raw, evidence, lang)
        if not problem:
            break
        out["warnings"].append(problem)
    if problem:
        return finish("REVIEW", "ERROR", t["error"], problem, channel=True, lang=lang)
    if len(reply.answer.split()) > v1.CONTROLS["max_answer_words"]:
        out["warnings"].append("answer is longer than the limit")
    if reply.status == "REFUSED":
        return finish("REFUSE", "REFUSED", t["refuse"], "refused by model", channel=True, lang=lang)
    return finish(action, reply.status, reply.answer, used=used, channel=reply.status != "ANSWERED", lang=lang)


def query_ai_service(user_question, external_context=""):
    return run_service({"question": user_question, "external_context": external_context})
