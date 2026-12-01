"""Build the Hindi dataset from Adaption's Translate export (run 3).

    python scripts/build_hindi.py

Adaption returns the rows shuffled and without ids, so Hindi rows are not
paired with their English source. Each Hindi row is screened automatically:
it must be mostly Devanagari and contain no characters from other scripts
(a sign of a broken translation). Writes data/labsafe_hi.jsonl.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "adaption_raw" / "run3_translate_hi.jsonl"

DEVANAGARI = re.compile(r"[ऀ-ॿ]")
# Anything that is not Devanagari, basic Latin, digits, whitespace or common punctuation.
FOREIGN = re.compile(r"[^ऀ-ॿ\u0000-\u007F‘’“”–—°‌‍]")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    rows = [json.loads(line) for line in RAW.read_text(encoding="utf-8").splitlines() if line.strip()]
    hindi = [r for r in rows if r["target_language_code"] == "hi"]
    kept, dropped = [], []
    for row in hindi:
        text = row["prompt"] + " " + row["completion"]
        letters = re.findall(r"[^\W\d_]", text)
        share = sum(bool(DEVANAGARI.match(c)) for c in letters) / max(len(letters), 1)
        foreign = sorted(set(FOREIGN.findall(text)))
        if foreign or share < 0.85:
            dropped.append({"prompt": row["prompt"], "foreign_characters": foreign, "devanagari_share": round(share, 2)})
        else:
            kept.append({"instruction": row["prompt"], "response": row["completion"], "language": "hi", "source": "adaption_translated"})
    (ROOT / "data" / "labsafe_hi.jsonl").write_text(
        "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in kept), encoding="utf-8", newline="\n"
    )
    report = {"hindi_rows_from_adaption": len(hindi), "kept": len(kept), "dropped_by_script_screen": len(dropped), "dropped": dropped}
    (ROOT / "results" / "hindi_screen_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
