"""Finds the evidence records for a question (Week 7).

Methods: keyword (BM25), embedding, hybrid (both ranks joined). The _links versions also add
the regulation or determination that completes a section, listed in config/retrieval_v2.json.
If the embedding service fails, keyword search is used.
"""
import json
import math
import re
import time
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
CONFIG = json.loads((ROOT / "config" / "retrieval_v2.json").read_text(encoding="utf-8"))
INDEX = ROOT / CONFIG["index_file"]
STOP = set(CONFIG["stopwords"])


def unit(record):
    return f"{record['group']}:{record['section']}"


def tokens(text):
    out = []
    for w in re.findall(r"[^\W_]+", text.lower()):
        if w in STOP:
            continue
        for end in ("nya", "kah", "lah", "ing", "ed", "es", "s"):   # light trimming, BM and English
            if w.endswith(end) and len(w) - len(end) >= 4:
                w = w[:-len(end)]
                break
        out.append(w)
    return out


class Retriever:
    def __init__(self, records, client, method=None):
        self.records, self.client, self.method = records, client, method or CONFIG["method"]
        self.ids = [i for i, r in records.items() if r["section"] != "Preamble"]
        self.docs = {i: Counter(tokens(records[i]["text"])) for i in self.ids}
        self.df = Counter(w for d in self.docs.values() for w in d)
        self.avg = sum(sum(d.values()) for d in self.docs.values()) / len(self.docs)
        data = np.load(INDEX, allow_pickle=False)
        if str(data["records_version"]) != CONFIG["records_version"] or set(self.ids) - set(data["ids"].tolist()):
            raise RuntimeError("Index and records do not match. Run build_index()")
        place = {i: n for n, i in enumerate(data["ids"].tolist())}
        self.vectors = data["vectors"][[place[i] for i in self.ids]].astype(np.float32)
        paired = {(unit(r), r["language"]) for r in records.values()}
        self.single = {u for u, _ in paired if (u, "en") not in paired or (u, "ms") not in paired}
        self.failed, self.seen = [], {}

    def allowed(self, lang):
        """Records in the language of the question, plus documents that exist in one language only."""
        return [n for n, i in enumerate(self.ids)
                if self.records[i]["language"] == lang or unit(self.records[i]) in self.single]

    def keyword(self, question, places):
        k1, b, n, scores = 1.5, 0.75, len(self.docs), {}
        for p in places:
            d = self.docs[self.ids[p]]
            size = sum(d.values())
            scores[p] = sum(math.log(1 + (n - self.df[w] + 0.5) / (self.df[w] + 0.5)) * d[w] * (k1 + 1)
                            / (d[w] + k1 * (1 - b + b * size / self.avg)) for w in tokens(question) if w in d)
        return [p for p in sorted(places, key=lambda p: -scores[p]) if scores[p] > 0]

    def embedding(self, question, places):
        if question not in self.seen:
            self.seen[question] = embed(self.client, [question], self.failed)[0]
        s = self.vectors[places] @ self.seen[question]
        return [places[n] for n in np.argsort(-s)]

    def rank(self, question, lang):
        places = self.allowed(lang)
        if self.method == "keyword":
            return self.keyword(question, places)
        key = self.keyword(question, places)[:30]
        try:
            emb = self.embedding(question, places)[:30]
        except ConnectionError:
            return key
        if self.method.startswith("embedding"):
            return emb
        joined = Counter()
        for weight, order in ((CONFIG["keyword_weight"], key), (1.0, emb)):
            for n, p in enumerate(order, 1):
                joined[p] += weight / (CONFIG["rank_constant"] + n)
        return [p for p, _ in joined.most_common()]

    def search(self, question, lang):
        """Returns record IDs, best first, within the evidence limits."""
        chosen, chars = [], 0
        by_unit = {}
        for i in self.ids:
            by_unit.setdefault((unit(self.records[i]), self.records[i]["language"]), []).append(i)

        def add(i):
            nonlocal chars
            size = len(self.records[i]["text"])
            if i not in chosen and len(chosen) < CONFIG["max_records"] and chars + size <= CONFIG["max_chars"]:
                chosen.append(i)
                chars += size

        for p in self.rank(question, lang)[:CONFIG["top_k"]]:
            i = self.ids[p]
            add(i)
            if self.method.endswith("_links"):
                for u in CONFIG["links"].get(unit(self.records[i]), []):
                    for j in by_unit.get((u, lang)) or by_unit.get((u, "ms"), []):
                        add(j)
        return chosen


def embed(client, texts, failed=None):
    last = None
    for attempt in range(CONFIG["max_attempts"]):
        start = time.perf_counter()
        try:
            r = client.embeddings.create(model=CONFIG["embedding_model"], input=texts, dimensions=CONFIG["dimensions"],
                                         timeout=CONFIG["timeout_seconds"] if len(texts) == 1 else 60)
            v = np.array([d.embedding for d in r.data], dtype=np.float32)
            return v / np.linalg.norm(v, axis=1, keepdims=True)
        except Exception as exc:
            last = f"embedding {type(exc).__name__} {getattr(exc, 'status_code', '') or ''}".strip()
            if failed is not None:
                failed.append(f"{last} after {time.perf_counter() - start:.1f}s")
    raise ConnectionError(last)


def build_index(records, client, batch=40, pause=31):
    """The free tier counts each text as one request, so batches are spaced out and saved as they finish."""
    ids = [i for i, r in records.items() if r["section"] != "Preamble"]
    part_file = ROOT / "data" / "raw" / "index_parts.npz"
    done = {}
    if part_file.exists():
        saved = np.load(part_file)
        done = dict(zip(saved["ids"].tolist(), saved["vectors"]))
    todo = [i for i in ids if i not in done]
    for n in range(0, len(todo), batch):
        if n:
            time.sleep(pause)
        now = todo[n:n + batch]
        done.update(zip(now, embed(client, [records[i]["text"] for i in now])))
        np.savez(part_file, ids=np.array(list(done)), vectors=np.vstack(list(done.values())))
    INDEX.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(INDEX, ids=np.array(ids), vectors=np.vstack([done[i] for i in ids]).astype(np.float16),
                        records_version=np.array(CONFIG["records_version"]), model=np.array(CONFIG["embedding_model"]))
    part_file.unlink(missing_ok=True)
    return len(ids)
