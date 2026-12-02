"""Build the Hindi dataset from Adaption's Translate export.

    python scripts/build_hindi.py

Adaption returns translated rows shuffled and without ids, so the input to
this run carried a number at the start of each question, for example
"(017) How do I ...". That number is used to pair each Hindi row with its
English source and is then removed.

Each pair is checked automatically:
  - the Hindi text must be mostly Devanagari, with no characters from other
    scripts (a sign of a broken translation);
  - every number in the English answer (15 minutes, 20 minutes, 75%) must
    also appear in the Hindi answer.

Writes data/labsafe_hi.jsonl, results/hindi_screen_report.json and
results/hindi_review.csv (English and Hindi side by side, for a reader to
mark).
"""
from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "adaption_raw" / "run5_translate_hi_ids.jsonl"
ENGLISH = ROOT / "data" / "adapted.jsonl"

DEVANAGARI = re.compile(r"[ऀ-ॿ]")
# Anything that is not Devanagari, basic Latin, or common punctuation.
FOREIGN = re.compile(r"[^ऀ-ॿ\u0000-\u007F‘’“”–—°‌‍]")
ID_PREFIX = re.compile(r"\s*[\(\[]?\s*([0-9०-९]{1,3})\s*[\)\]]?[\s.:।-]*")
DEVANAGARI_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")


def numbers(text: str) -> set[str]:
    return set(re.findall(r"\d+", text.translate(DEVANAGARI_DIGITS)))


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    english = [json.loads(line) for line in ENGLISH.read_text(encoding="utf-8").splitlines() if line.strip()]
    raw = [json.loads(line) for line in RAW.read_text(encoding="utf-8").splitlines() if line.strip()]
    hindi = [r for r in raw if r["target_language_code"] == "hi"]

    kept, dropped, review = [], [], []
    for row in hindi:
        match = ID_PREFIX.match(row["prompt"])
        row_id = int(match.group(1).translate(DEVANAGARI_DIGITS))
        question = row["prompt"][match.end():].strip()
        answer = row["completion"].strip()
        source = english[row_id - 1]

        text = question + " " + answer
        letters = re.findall(r"[^\W\d_]", text)
        share = sum(bool(DEVANAGARI.match(c)) for c in letters) / max(len(letters), 1)
        foreign = sorted(set(FOREIGN.findall(text)))
        missing_numbers = sorted(numbers(source["response"]) - numbers(answer))

        reasons = []
        if foreign:
            reasons.append("characters from another script: " + " ".join(foreign))
        if share < 0.85:
            reasons.append(f"only {share:.0%} Devanagari")
        if missing_numbers:
            reasons.append("numbers missing from the Hindi answer: " + ", ".join(missing_numbers))

        if reasons:
            dropped.append({"id": row_id, "english_question": source["instruction"], "reasons": reasons})
        else:
            kept.append(
                {"id": row_id, "instruction": question, "response": answer, "language": "hi", "source": "adaption_translated"}
            )
        review.append(
            [row_id, "dropped: " + "; ".join(reasons) if reasons else "kept", source["instruction"], question, source["response"], answer, ""]
        )

    kept.sort(key=lambda r: r["id"])
    review.sort(key=lambda r: r[0])
    (ROOT / "data" / "labsafe_hi.jsonl").write_text(
        "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in kept), encoding="utf-8", newline="\n"
    )
    with (ROOT / "results" / "hindi_review.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["id", "automatic check", "English question", "Hindi question", "English answer", "Hindi answer", "your verdict (ok / wrong / awkward + note)"])
        writer.writerows(review)

    report = {
        "hindi_rows_from_adaption": len(hindi),
        "paired_with_english_source": len(review),
        "kept": len(kept),
        "dropped": len(dropped),
        "dropped_rows": sorted(dropped, key=lambda d: d["id"]),
    }
    (ROOT / "results" / "hindi_screen_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
