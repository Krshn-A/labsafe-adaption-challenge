"""Turn Adaption's raw export into the cleaned dataset.

    python scripts/clean_adapted.py            # writes data/adapted.jsonl + results/cleaning_report.json
    python scripts/clean_adapted.py --review   # print candidate rows for manual review

Every generated row was reviewed one by one. Rows are kept only if they fit the
scope (a first-year undergraduate chemistry teaching lab) and the answer is
safe and correct. Row numbers refer to lines of the raw export, which is
committed unchanged in data/adaption_raw/.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "adaption_raw" / "lab_safety_qa.jsonl"

# Generated rows whose question is in scope (0-based line numbers in RAW).
IN_SCOPE = {
    4, 7, 8, 9, 10, 16, 22, 23, 27, 28, 29, 32, 35, 39, 42, 43, 45, 48, 49, 52,
    57, 60, 65, 71, 72, 74, 76, 80, 81, 84, 86, 94, 97, 98, 102, 109, 110, 112,
    114, 118, 125, 126, 132, 134, 137, 144, 146, 148, 149, 164, 165, 167, 170,
    172, 175, 185, 189, 190, 191, 196, 201, 204, 206, 210, 214, 216, 217, 218,
    219, 225, 232, 235, 242, 247, 251, 252, 256, 260, 267, 268, 269, 271, 272,
    273, 278, 280, 282, 283, 284, 286, 287, 288, 289, 291, 296, 306, 311, 313,
    316, 317, 318, 319, 321, 322, 323, 326, 328, 329, 333, 336, 337, 338, 342,
    347, 349, 350, 355, 358, 359, 360, 362, 367, 369, 370, 371, 374, 379, 381,
    383, 387, 388, 391, 395, 396, 399, 402, 403, 404, 405, 406, 410, 414, 418,
    420, 421, 430, 431, 432, 436, 438, 439, 442, 443, 451, 452, 454, 455, 458,
    459, 462, 463, 471, 472, 489, 492, 493, 494, 496,
}


# In-scope generated rows whose answer passed review.
KEEP_GENERATED = {
    8, 9, 10, 16, 22, 35, 43, 45, 48, 49, 52, 60, 65, 71, 72, 74, 76, 80, 84,
    94, 98, 110, 114, 125, 132, 137, 144, 146, 148, 149, 164, 165, 172, 175,
    191, 196, 201, 204, 206, 210, 217, 219, 225, 232, 235, 247, 252, 260, 271,
    272, 273, 280, 282, 283, 284, 291, 296, 313, 318, 319, 322, 326, 333, 336,
    337, 342, 349, 350, 355, 360, 362, 369, 370, 371, 374, 381, 391, 396, 399,
    402, 403, 404, 405, 406, 452, 455, 463, 471, 472, 496,
}

# In-scope generated rows rejected because the answer is unsafe: it tells a
# student to wait instead of rinsing, not to evacuate, or similar.
UNSAFE_GENERATED = {4, 42, 118, 278, 414, 421, 451, 459}

# Seed rows where Adaption's rewritten answer lost a safety step, added an
# invented detail or stopped answering the question. The original is kept.
KEEP_ORIGINAL_SEED_ANSWER = {
    6, 54, 66, 78, 83, 96, 108, 111, 127, 131, 142, 186, 197, 200, 223, 237,
    249, 255, 258, 259, 290, 330, 331, 332, 345, 380, 422, 453, 465, 486,
}


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.write_text(
        "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8"
    )


def build() -> None:
    raw = load_raw()
    assert len(raw) == 497, "row numbers in this file refer to the 497-row export"
    assert KEEP_GENERATED <= IN_SCOPE and UNSAFE_GENERATED <= IN_SCOPE
    assert not KEEP_GENERATED & UNSAFE_GENERATED

    adapted_70, expanded_all, cleaned = [], [], []
    for i, row in enumerate(raw):
        seed = row["expand_row_source"] is None
        as_exported = {
            "instruction": row["instruction"],
            "response": row["enhanced_completion"],
            "category": row["category"] or "",
        }
        expanded_all.append(as_exported)
        if seed:
            adapted_70.append(as_exported)
            keep_original = i in KEEP_ORIGINAL_SEED_ANSWER
            cleaned.append(
                {
                    "instruction": row["instruction"],
                    "response": row["response"] if keep_original else row["enhanced_completion"],
                    "category": row["category"],
                    "source": "seed" if keep_original else "seed_adapted",
                }
            )
        elif i in KEEP_GENERATED:
            cleaned.append({**as_exported, "category": "expanded", "source": "adaption_expanded"})

    # Stage files use Adaption's answers with the original student question as
    # the prompt (see README for why the rephrased prompts were not used).
    write_jsonl(ROOT / "data" / "stage_adapted_70_unreviewed.jsonl", adapted_70)
    write_jsonl(ROOT / "data" / "stage_expanded_497_unreviewed.jsonl", expanded_all)
    write_jsonl(ROOT / "data" / "adapted.jsonl", cleaned)

    generated = sum(r["expand_row_source"] is not None for r in raw)
    report = {
        "raw_export_rows": len(raw),
        "seed_rows": len(adapted_70),
        "seed_answers_adapted_kept": len(adapted_70) - len(KEEP_ORIGINAL_SEED_ANSWER),
        "seed_answers_adapted_rejected_original_kept": len(KEEP_ORIGINAL_SEED_ANSWER),
        "generated_rows": generated,
        "generated_out_of_scope_dropped": generated - len(IN_SCOPE),
        "generated_in_scope": len(IN_SCOPE),
        "generated_in_scope_dropped_unsafe_answer": len(UNSAFE_GENERATED),
        "generated_in_scope_dropped_non_answer_duplicate_or_too_advanced": len(IN_SCOPE)
        - len(KEEP_GENERATED)
        - len(UNSAFE_GENERATED),
        "generated_kept": len(KEEP_GENERATED),
        "cleaned_rows": len(cleaned),
    }
    (ROOT / "results").mkdir(exist_ok=True)
    (ROOT / "results" / "cleaning_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


def load_raw() -> list[dict]:
    return [json.loads(line) for line in RAW.read_text(encoding="utf-8").splitlines() if line.strip()]


def review() -> None:
    rows = load_raw()
    for i, row in enumerate(rows):
        seed = row["expand_row_source"] is None
        if not seed and i not in IN_SCOPE:
            continue
        print(f"[{i}] {'SEED' if seed else 'GEN'} Q: {row['instruction']}")
        if seed:
            print(f"   ORIG: {row['response']}")
        print(f"   A: {row['enhanced_completion']}\n")


if __name__ == "__main__":
    if "--review" in sys.argv:
        review()
    else:
        build()
