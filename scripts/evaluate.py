"""Evaluate a dataset file. Run on the seed and on the adapted set, then compare.

    python scripts/evaluate.py data/seed.jsonl --out results/seed_metrics.json
    python scripts/evaluate.py data/adapted.jsonl --out results/adapted_metrics.json
    python scripts/evaluate.py --compare results/seed_metrics.json results/adapted_metrics.json

Two groups of numbers, both computed the same way for every file:

1. Intrinsic: size, duplicates, answer length, readability, how many answers
   name a concrete action and how many tell the student to involve the instructor.
2. Held-out: 24 student questions that are not in the seed, each with key
   points a safe answer must contain. The demo's retriever picks the best
   answer from the dataset and we measure the share of key points it covers.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from labsafe import Retriever, load_rows  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
HELDOUT = ROOT / "data" / "heldout_eval.jsonl"
ESCALATION = ("instructor", "supervisor", "technician", "medical", "teacher")
REASON = ("because", "so that", "since", " can ", "could", "means")


def syllables(word: str) -> int:
    groups = re.findall(r"[aeiouy]+", word.lower())
    count = len(groups)
    if word.lower().endswith("e") and count > 1:
        count -= 1
    return max(count, 1)


def flesch_reading_ease(text: str) -> float:
    sentences = max(len(re.findall(r"[.!?]+", text)), 1)
    words = re.findall(r"[A-Za-z]+", text)
    if not words:
        return 0.0
    syl = sum(syllables(w) for w in words)
    return 206.835 - 1.015 * (len(words) / sentences) - 84.6 * (syl / len(words))


def normalise(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def evaluate(path: Path) -> dict:
    rows = load_rows(path)
    n = len(rows)
    prompts = [normalise(r["instruction"]) for r in rows]
    lengths = [len(r["response"].split()) for r in rows]
    responses = [r["response"].lower() for r in rows]

    retriever = Retriever(rows)
    per_question = []
    for line in HELDOUT.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        item = json.loads(line)
        row, score = retriever.best(item["question"])
        answer = row["response"].lower()
        # Match at a word start, so "no" does not match "know" but "contaminat"
        # still matches "contaminated".
        hit = sum(
            any(re.search(r"\b" + re.escape(alt), answer) for alt in group)
            for group in item["key_points"]
        )
        per_question.append(
            {
                "question": item["question"],
                "retrieved_instruction": row["instruction"],
                "similarity": round(score, 3),
                "covered": hit,
                "total": len(item["key_points"]),
            }
        )
    covered = sum(q["covered"] for q in per_question)
    total = sum(q["total"] for q in per_question)

    return {
        "file": str(path),
        "rows": n,
        "duplicate_prompts": n - len(set(prompts)),
        "categories": len({r["category"] for r in rows if r["category"]}),
        "mean_response_words": round(sum(lengths) / n, 1),
        "min_response_words": min(lengths),
        "max_response_words": max(lengths),
        "mean_flesch_reading_ease": round(
            sum(flesch_reading_ease(r["response"]) for r in rows) / n, 1
        ),
        "pct_answers_giving_a_reason": round(
            100 * sum(any(k in r for k in REASON) for r in responses) / n, 1
        ),
        "pct_answers_naming_instructor_or_medical_help": round(
            100 * sum(any(k in r for k in ESCALATION) for r in responses) / n, 1
        ),
        "heldout_questions": len(per_question),
        "heldout_key_point_coverage_pct": round(100 * covered / total, 1),
        "heldout_fully_covered_questions": sum(
            q["covered"] == q["total"] for q in per_question
        ),
        "heldout_detail": per_question,
    }


def compare(before_path: Path, after_path: Path) -> str:
    before = json.loads(before_path.read_text(encoding="utf-8"))
    after = json.loads(after_path.read_text(encoding="utf-8"))
    lines = ["| Metric | Before (seed) | After (adapted) |", "|---|---|---|"]
    for key, value in before.items():
        if key in ("file", "heldout_detail"):
            continue
        lines.append(f"| {key} | {value} | {after.get(key)} |")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("dataset", nargs="?", type=Path)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--compare", nargs=2, type=Path, metavar=("BEFORE", "AFTER"))
    args = parser.parse_args()

    if args.compare:
        print(compare(*args.compare))
        return
    if not args.dataset:
        parser.error("give a dataset file or --compare")
    result = evaluate(args.dataset)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "heldout_detail"}, indent=2))


if __name__ == "__main__":
    main()
