"""Hindi check, added AFTER the Adaption runs (not part of the frozen test).

    python scripts/evaluate_hindi.py

For each of 24 Hindi student questions (translations of the held-out
questions), run the same TF-IDF retrieval with a Devanagari-aware tokenizer
over (a) the English-only final dataset and (b) the Hindi dataset, and write
the matched question and answer to results/hindi_heldout_matches.md so the
matches can be judged by a Hindi reader.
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
HINDI_STOPWORDS = set("है हैं हूँ था थी के का की को में से पर और या तो ही भी क्या कैसे क्यों कब कौन मैं मेरा मेरी मेरे मुझे मुझसे यह वह इस उस एक कर करूं करना करें चाहिए सकता सकते लिए अगर यदि".split())


def tokens(text: str) -> list[str]:
    words = re.findall(r"[a-z0-9]+|[ऀ-ॿ]+", text.lower())
    return [w for w in words if w not in labsafe.STOPWORDS and w not in HINDI_STOPWORDS]


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    labsafe.tokens = tokens  # Devanagari-aware tokenizer for this script only
    questions = [json.loads(l)["question"] for l in (ROOT / "data" / "heldout_eval_hi.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    english = labsafe.Retriever(labsafe.load_rows(ROOT / "data" / "adapted.jsonl"))
    hindi = labsafe.Retriever(labsafe.load_rows(ROOT / "data" / "labsafe_hi.jsonl"))

    lines = ["# Hindi questions: what each dataset retrieves", "",
             "Added after the Adaption runs. `declined` means similarity was below the demo's threshold.", "",
             "| # | Hindi question | English-only dataset | Hindi dataset: matched question | Similarity |", "|---|---|---|---|---|"]
    answered_en = answered_hi = 0
    for i, q in enumerate(questions, 1):
        _, s_en = english.best(q)
        row, s_hi = hindi.best(q)
        en_cell = "declined" if s_en < MIN_SIMILARITY else "answered"
        hi_cell = "declined" if s_hi < MIN_SIMILARITY else row["instruction"]
        answered_en += s_en >= MIN_SIMILARITY
        answered_hi += s_hi >= MIN_SIMILARITY
        lines.append(f"| {i} | {q} | {en_cell} | {hi_cell} | {s_hi:.2f} |")
    (ROOT / "results" / "hindi_heldout_matches.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lines[5:]))
    print(f"\nEnglish-only dataset answered {answered_en} of {len(questions)}; Hindi dataset returned a match for {answered_hi} of {len(questions)}")


if __name__ == "__main__":
    main()
