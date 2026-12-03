# LabSafe: lab safety answers for first-year chemistry students, in English and Hindi

Submission for the Adaption Dataset Challenge (Hackyard x Adaption, Nov 16 to Dec 6, 2026).

**[Try the live demo](https://krshn-a.github.io/labsafe-adaption-challenge/)** · Original dataset: [`data/seed.jsonl`](data/seed.jsonl) · Improved datasets: [`data/adapted.jsonl`](data/adapted.jsonl) (English) and [`data/labsafe_hi.jsonl`](data/labsafe_hi.jsonl) (Hindi) · Evaluation results: [`results/`](results/) · Sample rows: [`results/sample_rows.md`](results/sample_rows.md)

**In one sentence:** LabSafe is for first-year chemistry students in India, many of whom studied science in Hindi, and it answers a lab safety question in plain English or Hindi with the action first, then the reason, and sends anything serious to the lab instructor.

![Demo: the same question answered in English, Hindi and Roman-letter Hindi](docs/labsafe_demo.gif)

## Before and after

A 70-row English seed became a reviewed, bilingual dataset of 315 rows, and an assistant that could not answer a single Hindi question now answers most of them.

| | Before (seed) | After (with Adaption) |
|---|---|---|
| Reviewed English question-answer pairs | 70 | **160** |
| Hindi question-answer pairs | 0 | **155** |
| Hindi student questions answered on-topic (of 24) | 0 | **14** from the dataset alone, **18** in the live demo |
| Everyday-phrased Hindi questions answered on-topic (of 14) | 0 (5 matched, all to the wrong English answer) | **6** from the dataset alone, **14** in the live demo |
| Topics covered | 10 categories | the same 10, plus gas leaks, gas cylinders, chemical storage, centrifuge faults, runaway reactions and more |
| Adaption quality grade (run 1) | C, score 6.0, 7.5th percentile | **B, score 7.4, 14.4th percentile** |
| English held-out test, fixed before any run | 66.3% | 65.1% (no gain) |

How to read this table:

- "From the dataset alone" uses the evaluation's original retriever. "In the live demo" adds the everyday-word map and matching changes made after user testing; the demo was tuned with some of the everyday-phrased questions in view, so treat 14 of 14 as an upper bound.
- The Hindi checks were designed after the Adaption runs and "on-topic" is our own judgement. Every match is listed in [`results/hindi_heldout_matches.md`](results/hindi_heldout_matches.md) so it can be checked.
- The English held-out test did not improve, and we say so. It was written alongside the seed and only covers the seed's topics, so it cannot see the 90 added questions. Details are in [Evaluation](#evaluation).

### Sample rows

Three of the 25 rows in [`results/sample_rows.md`](results/sample_rows.md), which shows 10 seed questions with the original and Adaption answers side by side, 5 generated questions, and 10 Hindi rows beside their English source. Rows there are taken by position, not hand-picked.

| | Question | Original answer | Adaption's answer | Kept |
|---|---|---|---|---|
| Rewrite kept | Can I wear sandals or open shoes in the lab? | No. Spilled chemicals and broken glass land on the floor and on feet. Wear closed shoes that cover the top of the foot. | Wear closed-toe shoes that fully cover your feet at all times. Open footwear like sandals exposes your skin to chemical spills, broken glass, and falling objects. This rule is mandatory to prevent serious injuries in the laboratory. | Adaption's |
| Rewrite rejected | How do I carry a large bottle of chemical across the lab? | Hold it with both hands, one under the base, or use a bottle carrier. Never carry a bottle by its cap or neck. | Alert your instructor immediately if you drop, spill, or break the container. Do not attempt to clean up hazardous spills or handle broken glass yourself. [...] | Original |

| | English (reviewed) | Hindi (Adaption Translate) |
|---|---|---|
| Question | I burned my finger on a hot plate. What should I do? | मैंने गर्म प्लेट पर अपनी उंगली जला ली है। मुझे क्या करना चाहिए? |
| Answer | Hold the burn under cool running water for about 20 minutes and tell your instructor. Do not put ice, butter or creams on it. | जलन को लगभग 20 मिनट तक ठंडे बहते पानी के नीचे रखें और अपने शिक्षक को बताएं। इस पर बर्फ, मक्खन या क्रीम न लगाएं। |

## What we learned

1. **Adaption's Translate was the clear win.** It carried our reviewed answers into Hindi without rewriting them: every number in the English answers (15 minutes, 20 minutes, 75%) appears in the Hindi answer in all 160 rows.
2. **Expansion works as a source of candidates, not finished rows.** Of 427 generated rows, 259 were off-topic and 8 gave unsafe advice. 90 passed review and more than doubled the dataset.
3. **A higher quality score did not mean safer advice.** Rewrite passes dropped first-aid steps and invented details even when the grade rose. Across the runs the score followed answer length: 7.5 for 461-word answers, 4.8 for the shortest and plainest.
4. **Students do not type textbook Hindi.** The translation says अम्ल; students type एसिड, acid or "acid haath pe gir gaya". A word map and testing by a Hindi-speaking chemistry student fixed matches the dataset alone could not.

## How this maps to the judging criteria

| Criterion | Where to look |
|---|---|
| Dataset quality and fit | [Dataset](#dataset): every kept row is in scope for a first-year teaching lab; rows whose main advice was unsafe or off-topic are removed and counted, and the two kept rows that still carry an unhelpful sentence are named in [Limitations](#limitations) |
| Measurable improvement | [Before and after](#before-and-after) and [Evaluation](#evaluation), including the results that did not improve |
| Clear problem, users and value | [Use case and users](#use-case-and-users) |
| Clear write-up of decisions, results and limits | [How Adaption was used](#how-adaption-was-used) for each run and decision, and [Limitations](#limitations) |

## Use case and users

First-year undergraduates walk into a chemistry lab with a printed rule sheet and little idea why the rules exist or what to do when something goes wrong. LabSafe answers their questions ("acid on my hand, what now?", "can I pour this down the sink?") with the action first, then the reason, pointing back to the lab instructor for anything serious.

Users: first-year chemistry and chemical engineering students, and the teaching assistants who brief them. Many first-year students in India studied science in Hindi at school and meet English-only lab rules for the first time at university, and plain-language lab safety material in Hindi is scarce. The Hindi rows are for them.

## Dataset

| File | What it is |
|---|---|
| `data/seed.jsonl` | **Original dataset.** 70 question-answer pairs across 10 categories (PPE, handling, fire, spills, glassware, waste, emergencies, labels, equipment, conduct) |
| `data/adapted.jsonl` | **Improved English dataset.** 160 reviewed rows: the 70 seed questions plus 90 questions generated by Adaption |
| `data/labsafe_hi.jsonl` | **Improved Hindi dataset.** 155 rows: Adaption's translation of the 160 reviewed rows, each paired by `id` with its English source, minus 5 removed by an automatic check |
| `data/heldout_eval.jsonl` | 24 held-out student questions with the key points a safe answer must contain (fixed before any run) |
| `data/heldout_eval_hi.jsonl` | 24 Hindi student questions (added after the runs) |
| `data/heldout_eval_hi_colloquial.jsonl` | 14 Hindi questions in everyday phrasing (added after the runs) |
| `data/hindi_synonyms.json` | Everyday-word map used by the demo: 445 variants mapped to 140 terms |
| `data/team_added.jsonl` | One question (in English and Hindi) that we wrote after user testing found a dangerous near-miss: sodium metal on skin was matched to the sodium hydroxide answer. Used by the demo only; not part of the evaluated datasets |
| `data/adaption_raw/` | Adaption's exports for every run, unchanged. **Unreviewed, contains unsafe answers, not for use** |
| `data/stage_*_unreviewed.jsonl` | Adaption's answers at each stage before review, used only for the comparison below. **Not for use** |

Format: JSONL. The English files have `instruction`, `response`, `category` and `source`; the Hindi file has `id`, `instruction`, `response`, `language` and `source`. `source` is `seed` (original answer kept), `seed_adapted` (Adaption's rewrite kept), `adaption_expanded` (generated by Adaption) or `adaption_translated`.

### Source and licence

The seed and the held-out questions were written from scratch for this project, not copied or scraped. They restate widely taught general lab safety practice and copy no text from any handbook or website. No personal or confidential data is included. The seed, the held-out sets and the code are released under CC BY 4.0 (see `LICENSE`). Rows generated, rewritten or translated by Adaption, and everything in `data/adaption_raw/`, are platform output from a free-plan account and are shared subject to Adaption's terms.

## How Adaption was used

All runs used the Adaption web app. Settings and Adaption's scores are recorded in [`results/adaption_evaluation.json`](results/adaption_evaluation.json). Total cost: 14 of the 1,000 free credits.

| Run | What it did | Outcome | Adaption dataset ID |
|---|---|---|---|
| 1 | Adaptive Data on the seed, with expansion | 90 of 427 generated rows and 40 of 70 rewritten answers kept after review | `065a38e9-7a35-4079-ae72-c203a0dceceb` |
| 2 | Adaptive Data on the reviewed rows, corrected Blueprint | Rejected | `fa68cd42-b53c-46f9-8fd6-22c998b5f2ff` |
| 3 | Translate to Hindi (run twice) | 155 of 160 rows kept | `cb1bafb6-97c7-4790-b426-ac5c30929f03` (unpaired, not used), `3aef9e7f-538a-42fe-947f-c3b25bf732f6` (used) |
| 4 | Adaptive Data on the reviewed rows, default recipe | Highest score, not used | `5fc5ce34-559a-4619-b10f-ef154303e926` |

### Run 1: adapt and expand the seed

- Input: the 70-row seed. Instruction dataset, columns mapped `instruction` to prompt and `response` to completion.
- Recipes on: Prompt Rephrase, Prompt Deduplication, Prompt Metadata Injection, House Special, Hallucination mitigation. Length: Concise.
- Expand: +430 rows of the same task. Cost: 6 credits. Output: 497 rows.
- Blueprint v1 asked for plain English, action first then reason, and: "for injuries, fires, spills and unknown chemicals, tell the student to alert the instructor".

What the row-by-row review of all 497 rows found:

| | Rows |
|---|---|
| Generated rows | 427 |
| Out of scope for a first-year chemistry lab (qubits, primates, fossils, simulations...) | 259 |
| In scope, answer unsafe (for example, told to wait for the instructor instead of rinsing acid off skin) | 8 |
| In scope, dropped as a non-answer ("alert your instructor, do not do anything yourself"), a near-duplicate or too advanced | 70 |
| **Generated rows kept** | **90** |
| Seed answers where Adaption's rewrite was kept | 40 of 70 |
| Seed answers where the rewrite lost a safety step or invented a detail, so the original was kept | 30 of 70 |

Two decisions followed:

1. **We did not use the rephrased prompts.** Prompt Rephrase and Metadata Injection turned short student questions into multi-part essay requests (average prompt length went from 9 to 80 words), which no longer matched the short answers. The final dataset keeps the original question text.
2. **Blueprint v1 over-steered.** The instructor rule was applied to almost everything, so answers such as "hold the burn under cool running water for 20 minutes" became "do not try to treat the burn yourself". That was our instruction's fault, and it is why review rejected so many rows.

The keep and drop lists are in `scripts/clean_adapted.py`, by row number of the raw export.

### Run 2: re-adapt the reviewed rows with a corrected Blueprint

- Input: the 160 reviewed rows. Recipes on: Deduplication, House Special, Hallucination mitigation. No prompt rephrase, no expansion. Cost: 2 credits.
- Blueprint v2 required the concrete action in the first sentence, every safety step kept, everyday words, 30 to 60 words, and one short mention of the instructor only where relevant.

Result: **rejected.** Answers were easier to read, but the rewrite invented details ("look for the binder on the lab wall"), gave some wrong advice (flush a bench spill with water for 15 minutes; move a cracked flask with tongs) and still added an instructor sentence to 98.8% of answers. Adaption's own score also fell (6.0 to 4.8, grade C to D). Run 2 output is kept in the repo for transparency but is not in the final dataset.

### Run 3: translate the reviewed rows into Hindi

- Input: the 160 reviewed English rows. Expand Your Dataset, Translate, Hindi, 100% of rows. Cost: 2 credits per run. Output: 320 rows (160 original, 160 Hindi).
- Unlike the rewrite passes, translation kept the content of our reviewed answers.
- Adaption returns translated rows shuffled and without ids, so we ran the translation a second time with a number at the start of each question ("(017) How do I ..."). All 160 numbers survived, which let us pair every Hindi row with its English source. The first, unpaired run is kept in `data/adaption_raw/` but is not used.
- An automatic check (`scripts/build_hindi.py`) then compared each pair. Every number in the English answers appears in the Hindi answer in all 160 rows. It removed 5 rows: 2 contained stray Cyrillic letters inside a Hindi sentence and 3 were left mostly in English. 155 rows remain.
- [`results/hindi_review.csv`](results/hindi_review.csv) lists every English row beside its Hindi translation for a fluent reader to mark. The Hindi rows have been checked automatically and spot-checked by hand, not yet reviewed one by one.

### Run 4: Adaption's default recipe, no Blueprint

Because both rewrite passes used a Blueprint we wrote, we also ran Adaption's defaults (Deduplication, House Special, Hallucination mitigation, no Blueprint, no length setting) on the same 160 reviewed rows. Cost: 2 credits.

Result: Adaption's best score for this project (6.0 to 7.5, grade B, percentile 7.5 to 24.6), and the answers we sampled were accurate and thorough. But they average 461 words with headings and bullet lists (up to 995 words), against 26 in the seed. On our held-out test they score the same as the final dataset (65.1%). An answer that takes two minutes to read is the wrong shape for a student with acid on their hand, and reviewing about 74,000 words of new safety text was beyond what we could do carefully, so run 4 is **not used** in the final dataset. It is in the repo unreviewed.

## Evaluation

The English held-out questions and the scoring code were committed in [`52a2cdb`](https://github.com/Krshn-A/labsafe-adaption-challenge/commit/52a2cdb) before the first Adaption run, and the matching logic has not been changed since.

1. **Adaption's own evaluation**: grade, score and percentile before and after each run.
2. **Intrinsic metrics** (`scripts/evaluate.py`): rows, answer length, Flesch reading ease.
3. **Held-out key-point coverage**: for each of 24 held-out questions, a TF-IDF retriever picks the best answer in the dataset and we measure the share of required key points that answer contains.

### English results

| Stage | Rows | Adaption grade (score) | Held-out coverage | Fully covered (of 24) | Reading ease | Mean answer words |
|---|---|---|---|---|---|---|
| Seed | 70 | C (6.0) | 66.3% | 14 | 69.2 | 26.2 |
| Run 1, 70 adapted rows, unreviewed | 70 | B (7.4), see note | 55.4% | 8 | 36.8 | 50.7 |
| Run 1, all 497 rows, unreviewed | 497 | B (7.4), see note | 50.6% | 6 | 29.7 | 52.3 |
| **Final: run 1 after review** | **160** | scored C (6.0) when re-uploaded | **65.1%** | **9** | **46.7** | **51.2** |
| Run 2, unreviewed (rejected) | 160 | D (4.8) | 42.2% | 4 | 67.5 | 43.4 |
| Run 4, default recipe, unreviewed (not used) | 160 | B (7.5) | 65.1% | 10 | 48.9 | 461.1 |

Note on the run 1 grade: Adaption reports one score for the run (6.0 to 7.4). Its Measure tab labels that version "Adapted, 70 rows" while showing a dataset size of 497, so we cannot tell whether the score covers the 70 rewritten rows or all 497.

What improved: the dataset more than doubled in reviewed rows (70 to 160) and now covers topics the seed did not. Review mattered: it lifted coverage from 50.6% for the raw Adaption output to 65.1%. Adaption's grade for run 1 rose from C to B.

What did not improve: held-out coverage against the seed, and readability. The final dataset matches the seed on coverage (65.1% against 66.3%) and is harder to read (46.7 against 69.2), because Adaption's answers are about twice as long and more formal.

### Hindi results (checks added after the runs)

`scripts/evaluate_hindi.py` asks 24 Hindi student questions (translations of the held-out questions) using the same retrieval with a Devanagari-aware tokenizer.

| Dataset | Hindi questions answered | On-topic answer |
|---|---|---|
| English only (160 rows) | 0 of 24 (all declined) | 0 |
| With Hindi rows (155 rows) | 24 of 24 | 14 of 24 |
| Live demo, after user testing | 24 of 24 | 18 of 24 |

**Everyday phrasing.** Adaption's translation uses formal Hindi (अम्ल, रसायन, प्रयोगशाला), but students type the English word in Hindi script (एसिड, केमिकल, लैब), mix in English, or type Hindi in Roman letters ("acid haath pe gir gaya"). The demo therefore maps 445 everyday variants onto 140 terms the dataset uses (`data/hindi_synonyms.json`). On 14 everyday-phrased questions:

| Hindi dataset | Matched | On-topic answer |
|---|---|---|
| Without the word map | 11 of 14 | 6 of 14 |
| With the word map, evaluation retriever | 14 of 14 | 11 of 14 |
| Live demo, after user testing | 14 of 14 | 14 of 14 |

The live-demo rows were measured by running the same questions through the published page. The demo was tuned after a Hindi-speaking chemistry student reported wrong matches, with some of these everyday questions in view, so its numbers are optimistic. "On-topic" is our own judgement of whether the matched question is the one being asked; every match from the evaluation script is listed in [`results/hindi_heldout_matches.md`](results/hindi_heldout_matches.md). These checks were designed after seeing the earlier results, so they carry less weight than the frozen English test.

### Reproduce

```
python scripts/clean_adapted.py
python scripts/build_hindi.py
python scripts/evaluate.py data/seed.jsonl --out results/seed_metrics.json
python scripts/evaluate.py data/adapted.jsonl --out results/adapted_metrics.json
python scripts/evaluate.py --compare results/seed_metrics.json results/adapted_metrics.json
python scripts/evaluate_hindi.py
python scripts/make_samples.py
```

## Demo

- Live: https://krshn-a.github.io/labsafe-adaption-challenge/
- Locally in a browser: `python -m http.server`, then http://localhost:8000
- Command line (English only): `python scripts/ask.py "a chemical got in my eye"`

The demo is a retrieval assistant over the final English and Hindi rows, not a fine-tuned model. It runs in the browser and sends nothing anywhere. No model was trained with AutoScientist: it needs about 1,000 rows, and we were not willing to pad a safety dataset with unreviewed rows to reach that.

After a Hindi-speaking chemistry student tested the live page and reported wrong matches, the demo's retrieval was changed in three ways: the stored question counts three times as much as its answer, everyday words are mapped onto the dataset's terms, and a Hindi question (in Devanagari or Roman letters) is answered only from Hindi rows. These changes are in the demo page only. The evaluation scripts still use the original retriever, so the dataset numbers above describe the datasets, not the tuned demo.

## Limitations

- General guidance only. Local lab rules, the instructor and the safety data sheet always take priority.
- The dataset is small and has not been reviewed by a safety officer. Review was done by checking each row against general lab safety practice.
- The English held-out test favours the seed: its key points were written alongside the seed, so seed wording matches them more easily than a correct paraphrase does. It checks for expected words, not correctness in general, and it does not cover the 90 added questions on new topics.
- The 90 added rows include paraphrases of the same intent (acid dilution appears several times, as do inhaled fumes and coat fires), so the number of new topics is smaller than 90.
- Review removed rows whose main advice was unsafe, but 2 of the 160 kept rows (rows 7 and 104, on carrying a beaker of hot liquid and on using a hot plate) still carry a side sentence from run 1's Blueprint telling the student not to deal with a burn themselves. That conflicts with the dataset's own burn answer (cool running water for 20 minutes). Their main advice is sound, so they were kept unedited rather than hand-altered; the same sentence is in their Hindi translations. We found this by searching all 160 answers for "do not attempt" and "yourself": 33 answers contain such a sentence, and the other 31 are appropriate (do not neutralise an acid burn, do not clean up a large spill, do not hunt for a gas leak).
- The Hindi sample in `results/sample_rows.md` shows the translation's weak spots: an English word left in place ("spills") and a wrong word for stirring (सराबोर) in the acid dilution answer.
- The Hindi rows are machine-translated by Adaption, checked automatically against their English source and spot-checked. They have not been reviewed row by row by a fluent reader, and technical terms are sometimes left in English or transliterated.
- The Hindi test questions were written by us after the runs, and the on-topic judgement is ours.
- The everyday-word map is hand-written and small, and Roman-letter Hindi is only partly covered: the map knows nouns such as haath and aankh, not verbs or grammar words.
- The retrieval demo returns the closest stored answer and can pick the wrong one. Matching is by words, so it cannot tell two chemicals with a shared name apart unless a row exists for each (sodium metal and sodium hydroxide were confused until we added a row). It declines when similarity is low.

## Team

Solo: Krishna Gaur ([Krshn-A](https://github.com/Krshn-A))
