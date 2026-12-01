"""Shared helpers: load datasets, find the prompt/response columns, TF-IDF retrieval.

Standard library only, so the evaluation and the demo run anywhere.
"""
from __future__ import annotations

import json
import math
import re
from collections import Counter
from pathlib import Path

PROMPT_KEYS = ("instruction", "prompt", "question", "input")
RESPONSE_KEYS = ("response", "completion", "output", "answer")
STOPWORDS = set(
    "a an the i my me is are was do does did to of in on at for and or it this that "
    "what when why how can should with be if you your we they there from as into".split()
)


def load_rows(path: str | Path) -> list[dict]:
    """Load a JSONL file into {instruction, response, category} rows.

    Column names differ between the seed and Adaption's export, so the prompt
    and response columns are detected from the known names.
    """
    rows = []
    for line_no, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        raw = json.loads(line)
        prompt = next((raw[k] for k in PROMPT_KEYS if raw.get(k)), None)
        response = next((raw[k] for k in RESPONSE_KEYS if raw.get(k)), None)
        if prompt is None or response is None:
            raise ValueError(f"{path}:{line_no}: no prompt/response column in {sorted(raw)}")
        rows.append(
            {
                "instruction": str(prompt).strip(),
                "response": str(response).strip(),
                "category": raw.get("category", ""),
            }
        )
    return rows


def tokens(text: str) -> list[str]:
    return [t for t in re.findall(r"[a-z0-9]+", text.lower()) if t not in STOPWORDS]


class Retriever:
    """TF-IDF cosine retrieval over question + answer text."""

    def __init__(self, rows: list[dict]):
        self.rows = rows
        docs = [tokens(r["instruction"] + " " + r["response"]) for r in rows]
        df = Counter(t for doc in docs for t in set(doc))
        n = len(docs)
        self.idf = {t: math.log((n + 1) / (c + 1)) + 1 for t, c in df.items()}
        self.vectors = [self._vector(doc) for doc in docs]

    def _vector(self, toks: list[str]) -> dict[str, float]:
        tf = Counter(toks)
        vec = {t: c * self.idf.get(t, 0.0) for t, c in tf.items()}
        norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
        return {t: v / norm for t, v in vec.items()}

    def best(self, question: str) -> tuple[dict, float]:
        q = self._vector(tokens(question))
        scored = [
            (sum(w * vec.get(t, 0.0) for t, w in q.items()), i)
            for i, vec in enumerate(self.vectors)
        ]
        score, index = max(scored)
        return self.rows[index], score
