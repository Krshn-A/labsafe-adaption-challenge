# LabSafe: a plain-language lab safety assistant for first-year chemistry students

Submission for the Adaption Dataset Challenge (Hackyard x Adaption, Nov 16 to Dec 6, 2026).

## Use case and users

First-year undergraduates walk into a chemistry lab with a printed rule sheet and little idea why the rules exist or what to do when something goes wrong. LabSafe answers their questions ("acid on my hand, what now?", "can I pour this down the sink?") in short, plain sentences: the action first, then the reason, and always pointing back to the lab instructor for anything serious.

Users: first-year chemistry and chemical engineering students, and the teaching assistants who brief them.

## Dataset

| File | What it is |
|---|---|
| `data/seed.jsonl` | 70 instruction/response pairs across 10 categories (PPE, handling, fire, spills, glassware, waste, emergencies, labels, equipment, conduct) |
| `data/adapted.jsonl` | The seed after Adaption's Adaptive Data. **Not produced yet.** |
| `data/heldout_eval.jsonl` | 24 held-out student questions with the key points a safe answer must contain |

Format: JSONL with `instruction`, `response` and `category` columns.

### Source and licence

The seed and the held-out questions were written from scratch for this project. They restate widely taught general lab safety practice and copy no text from any handbook or website. No personal or confidential data is included. Released under CC BY 4.0 (see `LICENSE`).

## How Adaption was used

`scripts/adaption_pipeline.py` uploads the seed and runs Adaptive Data with:

- column mapping `instruction` to prompt and `response` to completion
- deduplication and prompt rephrasing on, reasoning traces off
- concise length, hallucination mitigation on
- a Blueprint that asks for plain English, action first then reason, and escalation to the instructor
- expansion with rows similar to the seed

**Status: not run yet.** The run and its settings will be recorded here once it completes.

## Evaluation

The method was fixed before any Adaption run and is identical for both files (`scripts/evaluate.py`).

1. **Adaption's own evaluation**: grade and score before and after.
2. **Intrinsic metrics**: rows, duplicate prompts, answer length, Flesch reading ease, share of answers that give a reason, share that name the instructor or medical help.
3. **Held-out key-point coverage**: for each of the 24 held-out questions the demo's retriever picks the best answer in the dataset, and we measure the share of required key points that answer contains.

### Results

| Metric | Before (seed) | After (adapted) |
|---|---|---|
| Adaption grade / score | pending | pending |
| rows | 70 | pending |
| duplicate_prompts | 0 | pending |
| mean_response_words | 26.2 | pending |
| mean_flesch_reading_ease | 69.2 | pending |
| pct_answers_giving_a_reason | 45.7 | pending |
| pct_answers_naming_instructor_or_medical_help | 37.1 | pending |
| heldout_key_point_coverage_pct | 66.3 | pending |
| heldout_fully_covered_questions (of 24) | 14 | pending |

Reproduce:

```
python scripts/evaluate.py data/seed.jsonl --out results/seed_metrics.json
python scripts/evaluate.py data/adapted.jsonl --out results/adapted_metrics.json
python scripts/evaluate.py --compare results/seed_metrics.json results/adapted_metrics.json
```

## Demo

- Live: https://krshn-a.github.io/labsafe-adaption-challenge/
- Locally in a browser: open `index.html` through a web server (`python -m http.server`, then http://localhost:8000). It retrieves the best answer in the browser; nothing typed is sent anywhere.
- Command line: `python scripts/ask.py "acid on my hand"`

The demo is a retrieval assistant over the dataset, not a fine-tuned model. No model was trained with AutoScientist.

## Limitations

- General guidance only. Local lab rules, the instructor and the safety data sheet always take priority.
- The seed is small (70 rows) and written by one student; it has not been reviewed by a safety officer.
- English only.
- The keyword-based held-out metric rewards answers containing expected words; it does not judge correctness of anything beyond those key points.
- The retrieval demo returns the closest stored answer, so it cannot handle questions outside the dataset's topics; it declines when similarity is low.

## Team

Solo: [Krshn-A](https://github.com/Krshn-A)
