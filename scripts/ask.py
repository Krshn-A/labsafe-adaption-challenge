"""Command-line demo of the lab safety assistant.

    python scripts/ask.py "a chemical got in my eye"
    python scripts/ask.py            (interactive)

Answers come from data/adapted.jsonl when it exists, otherwise the seed.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from labsafe import Retriever, load_rows  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
MIN_SIMILARITY = 0.12


def answer(retriever: Retriever, question: str) -> str:
    row, score = retriever.best(question)
    if score < MIN_SIMILARITY:
        return "I don't have a reliable answer for that. Please ask your lab instructor."
    return f"{row['response']}\n  (matched: {row['instruction']})"


def main() -> None:
    adapted = ROOT / "data" / "adapted.jsonl"
    path = adapted if adapted.exists() else ROOT / "data" / "seed.jsonl"
    retriever = Retriever(load_rows(path))
    print(f"Lab safety assistant ({path.name}, {len(retriever.rows)} answers). "
          "In an emergency, call your instructor first.")
    if len(sys.argv) > 1:
        print(answer(retriever, " ".join(sys.argv[1:])))
        return
    while True:
        try:
            question = input("\nYou: ").strip()
        except EOFError:
            break
        if not question or question.lower() in ("quit", "exit"):
            break
        print(answer(retriever, question))


if __name__ == "__main__":
    main()
