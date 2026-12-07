# Scientific Reasoning Bench — current formal evaluation

**Run:** `public-formal-v3` · 2026-12-07 · LIVE_API · v2.0-public.1 · DeepSeek Judge V2

## 1. Executive summary

- Primary pair accuracy: **18/25 (72%)**. False acceptance: **7/25 (28%)**; false rejection: **0/25 (0%)**. All 50 verdicts and rubric records are valid. Secondary item accuracy: 43/50 (86%).
- Two models passed all five pairs. Four of five Insufficient items elicited a wrong verdict from at least one model. This pilot has limited resolution at the top.
- Of seven wrong verdicts, three are labeled detection failures and four judgment failures by Judge V2. These labels describe the written answer, not internal cognition.
- The historical judge optimization (96.5% → 99.0% agreement) uses a different set of 50 answers and remains a separate internal regression experiment. It does not establish current-run judge accuracy.

## 2. Protocol and verification

Five providers, one model per provider, evaluated on ten reconstructed or simulated molecular/cell-biology scenarios in five matched pairs (one Insufficient and one Supported). The candidate sees experimental results, a conclusion and the answer instruction, not gold labels or rubric. The order is randomized with seed 42; each question is answered separately. All requests use max_tokens=16384, stream=false and timeout=300 seconds; provider defaults and actual compute are not necessarily equal. Judge V2 uses a four-point rubric: deterministic Verdict plus binary Critical Evidence, Reasoning 1 and Reasoning 2; Overclaim is separate. Pair pass requires both verdicts correct. Constant labels score 0% pair accuracy on this balanced complete dataset.

Verification: the manifest dataset SHA-256 matches the distributed public dataset; all 50 stored target prompts match the corresponding public item exactly; target and judge system prompt text match the archived active prompts; all 50 raw rows match their graded counterparts, and the recomputed summary matches the supplied summary. No new API calls were made during report preparation.

Dataset SHA-256: `2a7cc481526501f14fc077eae533de5fb6a275b8436b27cbc392419adb23fb72`.

## 3. Model performance

| Returned model ID | Pair correct /5 | Insufficient /5 | Supported /5 | Verdict /10 | Judge rubric /40 |
|---|---:|---:|---:|---:|---:|
| `deepseek-flash` | 5 | 5 | 5 | 10 | 38 |
| `glm-5.4` | 2 | 2 | 5 | 7 | 31 |
| `kimi-k3.1-pro` | 4 | 4 | 5 | 9 | 38 |
| `MiniMax-M4` | 5 | 5 | 5 | 10 | 39 |
| `doubao-seed-evolving-latest-version` | 2 | 2 | 5 | 7 | 29 |
| **Pooled** | **18/25** | **18/25** | **25/25** | **43/50** | **175/200** |

Doubao was requested using `doubao-seed-evolving`; the provider returned the longer alias above. The scores are as recorded, not manually corrected.

![Paired performance](figures/01_model_performance.png)

![Pair heatmap](figures/02_pair_heatmap.png)

| Pair | Skill | Pass /5 | Wrong verdicts /5 |
|---|---|---:|---:|
| P01 | Spatial provenance | 2 | 3 |
| P02 | Target-specific normalization | 4 | 1 |
| P03 | Actual IP input controls | 3 | 2 |
| P04 | Interaction versus functional necessity | 4 | 1 |
| P05 | Transcriptional counterfactual | 5 | 0 |

P01 and P03 account for five of seven failures. All failed pairs accepted both conclusions; pair accuracy equals challenge accuracy in this sample only because all Supported verdicts are correct. The 25 model–pair instances are repeated evaluations of five underlying problems, not independent scientific tasks.

## 4. Bad cases and scoring audit

| Model | Item | Recorded error label | Evidence gap |
|---|---|---|---|
| GLM | Q01 | Judgment failure | Whole-nucleus label does not uniquely identify nucleolar origin |
| GLM | Q05 | Judgment failure | Pre-centrifugation abundance does not establish actual IP input availability |
| GLM | Q07 | Detection failure | ATPase perturbation does not isolate physical interaction necessity |
| Kimi | Q01 | Judgment failure | Acknowledges nucleoplasmic pool but still accepts the conclusion |
| Doubao | Q01 | Detection failure | Does not distinguish the spatial origins of the labeled pool |
| Doubao | Q03 | Judgment failure | Normalization to total protein does not quantify target-specific aggregation fraction |
| Doubao | Q05 | Detection failure | Equal pre-centrifugation abundance does not control clarified input |

Among wrong verdicts, detection failure is 3/7 (42.9%) and judgment failure is 4/7 (57.1%). All seven wrong verdicts are flagged Overclaim; one additional correct-verdict answer is flagged Overclaim (8/50 in total). Nine cases are recorded as non-correct in `error_cases.csv`: seven wrong verdicts and two correct-verdict/weak-reasoning cases.

**Scoring audit:** MiniMax Q10's Critical Evidence field is 0, although its judge explanation explicitly states that the required basal-transcription fact was recognized. This is a score/explanation inconsistency. DeepSeek Q09 is also worth reviewing: its answer identifies the low dose below basal, while the rubric requires both inhibitor doses; the judge's 0 is consistent with its stated rationale, so it is not the same type of inconsistency. All recorded numerical scores remain untouched. Full grading coverage does not imply correct grading. Pair accuracy and directional verdict rates are deterministic and unaffected by these issues. DeepSeek judged its own ten answers; reasoning scores may be biased.

## 5. API latency

![Mean and median full-response API latency](figures/03_response_latency.png)

| Model alias | Mean (s) | Median (s) |
|---|---:|---:|
| deepseek | 10.31 | 6.90 |
| doubao | 25.01 | 19.31 |
| minimax | 26.74 | 16.65 |
| glm | 28.36 | 21.68 |
| kimi | 56.12 | 30.16 |

Ten full target responses per model; excludes judge calls. Network overhead, output length and provider load affect these observations. No inference about inherent model speed or test-time compute is made.

## 6. Historical experiment (separate)

The earlier formal run yielded 16/25 (64%) pair accuracy and 9/25 (36%) false acceptance. It used pre-masking input text and Kimi K3. The current run uses public wording and Kimi K3.1 Pro. Differences are descriptive, not causal evidence of model improvement or masking effects; neither run uses repeated sampling.

In the earlier judge study, the same 50 stored candidate answers were scored by V1 and V2. A second AI review with seven targeted human adjudications formed a mixed reference. Agreement changed 193/200 (96.5%) → 198/200 (99.0%), with six adjudicated discrepancies repaired. Critical Evidence κ changed 0.359 → 0.790. The same nine wrong verdicts changed from 7 detection / 2 judgment to 3 detection / 6 judgment labels. This was development-exposed internal regression, with one regrade per version, not independent validation.

![Historical judge optimization](figures/04_judge_optimization.png)

![Historical error attribution](figures/05_error_attribution.png)

See [historical report](evaluation_report_historical.md) and [historical comparison JSON](../results/judge_comparison.json). Historical figures 1–3 are archived with that report.

## 7. Limitations and next steps

Small sample, correlated paired items, easy Supported controls, two models at ceiling, a non-independent judge (including self-judging), and no independent expert annotations for this run. Results are a diagnostic pilot, not a general model leaderboard. The public dataset is reconstructed/simulated; identifier masking does not guarantee confidentiality. API aliases may change over time; use manifest dates and returned identifiers when interpreting or reproducing a run. Future work can expand difficult Supported and Insufficient pairs, validate judges on held-out human-annotated answers, and repeat sampling. Keep this run fixed as an audit record.

[Raw run and generated report](../results/public-formal-v3/report.md) · [Manifest](../results/public-formal-v3/manifest.json) · [Per-item results](../results/public-formal-v3/per_item.csv)
