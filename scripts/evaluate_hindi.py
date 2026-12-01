"""Hindi checks, added AFTER the Adaption runs (not part of the frozen test).

    python scripts/evaluate_hindi.py

1. 24 Hindi student questions (translations of the held-out questions) are
   asked of (a) the English-only final dataset and (b) the Hindi dataset,
   using the same TF-IDF retrieval with a Devanagari-aware tokenizer.
2. 14 questions in everyday phrasing (English words written in Hindi script,
   and Hindi typed in Roman letters) are asked of the Hindi dataset with and
   without the everyday-word map in data/hindi_synonyms.json.

Every match is written to results/hindi_heldout_matches.md so a Hindi reader
can judge it.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import labsafe  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
MIN_SIMILARITY = 0.12
HINDI_STOPWORDS = set(
    "है हैं हूँ था थी के का की को में से पर और या तो ही भी क्या कैसे क्यों कब कौन मैं मेरा मेरी मेरे "
    "मुझे मुझसे यह वह इस उस एक कर करूं करना करें चाहिए सकता सकते लिए अगर यदि".split()
)
SYNONYMS: dict[str, str] = {}  # empty unless the everyday-word map is switched on


def tokens(text: str) -> list[str]:
    words = re.findall(r"[a-z0-9]+|[ऀ-ॿ]+", text.lower())
    words = [SYNONYMS.get(w, w) for w in words]
    return [w for w in words if w not in labsafe.STOPWORDS and w not in HINDI_STOPWORDS]


def read_questions(name: str) -> list[str]:
    text = (ROOT / "data" / name).read_text(encoding="utf-8")
    return [json.loads(line)["question"] for line in text.splitlines() if line.strip()]


def cell(row: dict, score: float) -> str:
    return "declined" if score < MIN_SIMILARITY else row["instruction"]


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    labsafe.tokens = tokens  # Devanagari-aware tokenizer for this script only
    english_rows = labsafe.load_rows(ROOT / "data" / "adapted.jsonl")
    hindi_rows = labsafe.load_rows(ROOT / "data" / "labsafe_hi.jsonl")
    word_map = json.loads((ROOT / "data" / "hindi_synonyms.json").read_text(encoding="utf-8"))

    # 1. Translated held-out questions, no word map.
    questions = read_questions("heldout_eval_hi.jsonl")
    english, hindi = labsafe.Retriever(english_rows), labsafe.Retriever(hindi_rows)
    lines = [
        "# Hindi questions: what each dataset retrieves",
        "",
        "Added after the Adaption runs. `declined` means similarity was below the demo's threshold.",
        "",
        "## Translated held-out questions",
        "",
        "| # | Hindi question | English-only dataset | Hindi dataset: matched question |",
        "|---|---|---|---|",
    ]
    answered_en = answered_hi = 0
    for i, q in enumerate(questions, 1):
        _, s_en = english.best(q)
        row, s_hi = hindi.best(q)
        answered_en += s_en >= MIN_SIMILARITY
        answered_hi += s_hi >= MIN_SIMILARITY
        lines.append(f"| {i} | {q} | {'declined' if s_en < MIN_SIMILARITY else 'answered'} | {cell(row, s_hi)} |")
    summary = [f"Translated questions: English-only answered {answered_en} of {len(questions)}; Hindi dataset matched {answered_hi} of {len(questions)}"]

    # 2. Everyday phrasing, with and without the word map.
    everyday = read_questions("heldout_eval_hi_colloquial.jsonl")
    results = {}
    for label, mapping in (("without", {}), ("with", word_map)):
        SYNONYMS.clear()
        SYNONYMS.update(mapping)
        retriever = labsafe.Retriever(hindi_rows)
        results[label] = [retriever.best(q) for q in everyday]
    SYNONYMS.clear()
    lines += [
        "",
        "## Everyday phrasing (English words in Hindi script, and Roman-letter Hindi)",
        "",
        "| # | Question | Without word map | With word map |",
        "|---|---|---|---|",
    ]
    for i, q in enumerate(everyday, 1):
        lines.append(f"| {i} | {q} | {cell(*results['without'][i - 1])} | {cell(*results['with'][i - 1])} |")
    for label in ("without", "with"):
        matched = sum(score >= MIN_SIMILARITY for _, score in results[label])
        summary.append(f"Everyday phrasing {label} word map: matched {matched} of {len(everyday)}")

    (ROOT / "results" / "hindi_heldout_matches.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lines[-len(everyday) - 2:]))
    print("\n" + "\n".join(summary))


if __name__ == "__main__":
    main()
