"""Run the seed through Adaption's Adaptive Data and download the result.

    pip install "adaption>=0.9.0"
    set ADAPTION_API_KEY in the environment (Settings > API keys in the app)

    python scripts/adaption_pipeline.py estimate    # credits quote, starts nothing
    python scripts/adaption_pipeline.py run         # upload, adapt, evaluate, download

Writes data/adapted.jsonl and results/adaption_evaluation.json.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

from adaption import Adaption

ROOT = Path(__file__).resolve().parent.parent
SEED = ROOT / "data" / "seed.jsonl"
STATE = ROOT / "results" / "adaption_run.json"

COLUMN_MAPPING = {"prompt": "instruction", "completion": "response"}
BLUEPRINT = (
    "You are a lab safety explainer for first-year undergraduate chemistry students. "
    "Answer in plain English with short sentences. Start with the action to take, "
    "then give the reason in one or two sentences. Never give advice that replaces "
    "the lab instructor: for injuries, fires, spills and unknown chemicals, tell the "
    "student to alert the instructor. Do not invent rules, numbers or chemical "
    "properties. Keep every safety fact from the original answer."
)
ADAPT_OPTIONS = dict(
    column_mapping=COLUMN_MAPPING,
    training_type="instruction_dataset",
    recipe_specification={
        "recipes": {"deduplication": True, "prompt_rephrase": True, "reasoning_traces": False}
    },
    brand_controls={
        "length": "concise",
        "hallucination_mitigation": True,
        "blueprint": BLUEPRINT,
    },
    # Grow the 70-row seed with rows similar to it; billed 1 credit per 100 rows.
    expand={"similar_rows": 430, "domain_rows": 0, "general_rows": 0},
)


def upload(client: Adaption) -> str:
    dataset = client.datasets.upload_file(str(SEED))
    dataset_id = dataset.dataset_id
    while client.datasets.get_status(dataset_id).row_count is None:
        time.sleep(3)
    return dataset_id


def main() -> None:
    mode = sys.argv[1] if len(sys.argv) > 1 else "estimate"
    client = Adaption()  # reads ADAPTION_API_KEY
    STATE.parent.mkdir(exist_ok=True)

    state = json.loads(STATE.read_text()) if STATE.exists() else {}
    if "dataset_id" not in state:
        state["dataset_id"] = upload(client)
        STATE.write_text(json.dumps(state, indent=2))
    dataset_id = state["dataset_id"]
    print("dataset_id:", dataset_id)

    estimate = client.datasets.adapt(dataset_id, estimate=True, **ADAPT_OPTIONS)
    print("estimated credits:", estimate.estimated_credits_consumed)
    if mode != "run":
        return

    run = client.datasets.adapt(dataset_id, **ADAPT_OPTIONS)
    state["run_id"] = run.run_id
    STATE.write_text(json.dumps(state, indent=2))
    status = client.datasets.wait_for_completion(dataset_id, timeout=3600)
    print("status:", status.status)

    client.datasets.download(dataset_id, file_format="jsonl").write_to_file(
        str(ROOT / "data" / "adapted.jsonl")
    )
    evaluation = client.datasets.get_evaluation(dataset_id)
    while evaluation.status in ("pending", "running"):
        time.sleep(10)
        evaluation = client.datasets.get_evaluation(dataset_id)
    (ROOT / "results" / "adaption_evaluation.json").write_text(
        evaluation.model_dump_json(indent=2), encoding="utf-8"
    )
    print("evaluation:", evaluation.status, evaluation.quality)


if __name__ == "__main__":
    main()
