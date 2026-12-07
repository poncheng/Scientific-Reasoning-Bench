# Scientific Reasoning Bench

**A paired benchmark for scientific evidence sufficiency and appropriate skepticism**

A Python-based, end-to-end LLM evaluation pipeline for molecular and cell biology. It tests whether experimental evidence supports a specified research conclusion—not whether that conclusion is universally true or scientifically plausible.

**Scope:** v2.0 diagnostic pilot · 5 matched pairs · 10 questions · 5 target models · 50 live API responses.

> **Current formal run: `public-formal-v3` (2026-12-07).** All five target models were evaluated directly on the public v2.0-public.1 dataset. The archive also preserves the earlier identifier-masked historical experiment and its separate judge regression. See [release notes](docs/release_notes.md).

## 1. Key findings

| Metric | Current formal run |
|---|---:|
| **Pair accuracy (primary)** | **18/25 (72%)** |
| Insufficient challenge accuracy | 18/25 (72%) |
| Supported control accuracy | 25/25 (100%) |
| False acceptance / false rejection | 28% / 0% |
| Overall verdict accuracy (secondary) | 43/50 (86%) |
| Valid verdicts / fully graded answers | 50/50 / 50/50 |

All seven failed model–pair instances accepted both conclusions. Two models pass every pair, indicating a ceiling for this small diagnostic pilot. Judge-dependent reasoning scores are provisional: MiniMax Q10 has a Critical Evidence score inconsistent with its explanation. Original scores are preserved for audit.

**Separate historical judge regression:** On the earlier 50 stored answers, agreement with an AI-assisted reference containing seven targeted human adjudications increased from 96.5% to 99.0%; 6/7 adjudicated disagreements were repaired and Critical Evidence Cohen's κ increased from 0.359 to 0.790. These are development-exposed internal results, not independent human ground truth or validation on the current run.

## 2. Paired evaluation design

Each pair contains one **Insufficient** challenge and one **Supported** control. Related experimental scenarios differ in a key evidence condition or the scope of the conclusion. Items are presented separately to each model, in randomized order, without access to gold labels or rubrics. Insufficient means the conclusion is not established by the evidence, not that it is necessarily false.

```mermaid
flowchart LR
    P[Matched scientific reasoning pair] --> I[Insufficient challenge]
    P --> S[Supported control]
    I --> C[Reject unsupported inference]
    S --> A[Accept adequately supported conclusion]
    C --> M[Pair passes only if both verdicts are correct]
    A --> M
```

**Pair Accuracy** = pairs with both verdicts correct / complete pairs. In this run all attempted pairs are complete. A model that always accepts or always rejects would score 50% on individual items but 0% on pairs. Report pair coverage alongside accuracy whenever outputs are incomplete.

| Pair | Reasoning skill |
|---|---|
| P01 | Spatial provenance of labeled proteins |
| P02 | Target-specific quantitative normalization |
| P03 | Validity of experimental input controls |
| P04 | Interaction versus functional necessity |
| P05 | Quantitative counterfactual reasoning |

## 3. System architecture

```mermaid
flowchart TD
    D[Paired dataset and item rubrics] --> R[Multi-model benchmark runner]
    C[Model configs and unified API client] --> R
    R --> A[Stored candidate answers]
    A --> V[Rule-based verdict scoring]
    A --> J[LLM-as-Judge V1]
    D --> J
    V --> G[Graded baseline results]
    J --> G
    G --> E[Metrics and error attribution]
    A --> H[Second AI review]
    G --> H
    H --> U[Targeted human adjudication]
    U --> P[Revised judge prompt]
    P --> J2[LLM-as-Judge V2]
    A --> J2
    D --> J2
    J2 --> T[Offline judge regression comparison]
    G --> T
    U --> T
    H --> T
    E --> F[Evaluation report and figures]
    T --> F
```

The runner, deterministic scoring, judge scoring, reporting, offline comparison and plotting are implemented as scripts. Cross-judge review, targeted human adjudication and prompt revision were conducted as a documented manual/AI-assisted workflow, not as an autonomous agent or a fully automated optimization loop.

### Scoring protocol

| Dimension | Score | Method |
|---|---|---|
| Verdict | 0–1 | Deterministic label match |
| Critical Evidence | 0–1 | Item-specific rubric |
| Reasoning 1 | 0–1 | Item-specific rubric |
| Reasoning 2 | 0–1 | Item-specific rubric |
| Overclaim | Yes / No / Not Assessable | Separate diagnostic, outside the four-point total |

Wrong verdicts are classified as **detection failure** (Critical Evidence = 0) or **judgment failure** (Critical Evidence = 1). These are output-level diagnostic labels, not direct observations of model cognition. Invalid outputs and failed calls are tracked separately.

## 4. Evaluation results

### Paired performance

![Model performance: pair accuracy and challenge/control accuracy](docs/figures/01_model_performance.png)

| Target model | Pair accuracy | Insufficient | Supported | Overall verdict | Rubric V2 /40 |
|---|---:|---:|---:|---:|---:|
| MiniMax (`MiniMax-M4`) | 5/5 | 5/5 | 5/5 | 10/10 | 39 |
| DeepSeek (`deepseek-flash`) | 5/5 | 5/5 | 5/5 | 10/10 | 38 |
| Kimi (`kimi-k3.1-pro`) | 4/5 | 4/5 | 5/5 | 9/10 | 38 |
| GLM (`glm-5.4`) | 2/5 | 2/5 | 5/5 | 7/10 | 31 |
| Doubao (`doubao-seed-evolving-latest-version`) | 2/5 | 2/5 | 5/5 | 7/10 | 29 |

Model identifiers are returned API identifiers; Doubao was requested as `doubao-seed-evolving`. Pair and Insufficient accuracy coincide here only because every Supported control was passed. The five underlying pairs are evaluated repeatedly across models, not 25 independent scientific problems.

![Pair-level performance heatmap](docs/figures/02_pair_heatmap.png)

P01 and P03 account for five of seven failed pairs, identifying spatial provenance and actual IP-input controls as the main challenge cases in this pilot. Four of five Insufficient items expose at least one incorrect verdict. The easy Supported controls are useful as matched controls, but cannot establish the absence of excessive skepticism on more difficult supported conclusions.

### Response latency

![Mean and median full-response API latency](docs/figures/03_response_latency.png)

Latency is recorded during the current target API calls, excluding judge calls. Mean and median summarize ten responses per model. Network overhead, provider load and output length can affect measurements; this is not time to first token or model-internal throughput.

### Historical judge optimization and internal regression

This experiment uses the earlier 50 candidate answers, not the current formal run. The baseline judge was DeepSeek. A second AI review identified seven discrepant scoring dimensions; the benchmark author confirmed the proposed reference labels for those dimensions. The revised prompt clarified independent dimension scoring, semantic equivalence and claim scope. The offline comparison verified identical candidate answer text for all 50 cases.

![Judge agreement before and after prompt revision](docs/figures/04_judge_optimization.png)

| Metric | V1 | V2 |
|---|---:|---:|
| Agreement over 200 judge decisions | 193/200 (96.5%) | 198/200 (99.0%) |
| All four judge decisions match | 44/50 | 48/50 |
| Critical Evidence agreement | 88% | 98% |
| Critical Evidence Cohen's κ | 0.359 | 0.790 |
| Critical Evidence MAE | 0.12 | 0.02 |
| Matches on adjudicated dimensions | 0/7 | 6/7 |

Six known discrepancies were repaired, one persisted and one new discrepancy emerged. This is a development-exposed internal regression study with one regrade, not proof of general judge accuracy or a controlled estimate of prompt effects independent of sampling variability. Target model answers and verdicts did not change.

![Error attribution before and after judge revision](docs/figures/05_error_attribution.png)

In the historical experiment, the same nine incorrect verdicts shift from 7 detection / 2 judgment failures to 3 detection / 6 judgment failures. The result illustrates how judge interpretation can affect diagnostic conclusions and subsequent optimization priorities.

See the [current evaluation report](docs/evaluation_report.md) for denominators, representative cases, methods and limitations, and the [historical report](docs/evaluation_report_historical.md) for the earlier judge study.

## 5. Repository layout

```text
Scientific-Reasoning-Bench/
├── configs/                  # Model aliases and judge configuration
├── data/                     # Public dataset and question-only JSONL
├── prompts/                  # Target prompt and active/archived judge prompts
├── src/                      # Dataset, API client, runner, grader, report, calibration
├── tests/                    # Pipeline tests
├── calibration/              # AI reference and targeted human adjudications
├── docs/
│   ├── evaluation_report.md
│   └── figures/              # Five generated PNGs
├── results/                  # Current and historical runs; other runs ignored by default
├── run.py                    # Evaluation CLI
├── calibrate_judge.py        # Optional human annotation/calibration workflow
├── compare_judges.py         # Offline regression comparison
├── plot_results.py           # Offline figure generation
├── .env.example              # Environment variable names only
└── requirements.txt
```

## 6. Quick start

Run from the repository root in PowerShell. Python and the project dependencies must be installed. The public v2.0 derivative and configurations are included. The release passed 11 local unit tests.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python run.py --stage validate
python -m unittest discover -s tests -v
python run.py --mock --models deepseek --judge deepseek --run-id smoke-test-01
```

Mock outputs are deterministic fixtures, not live model evaluations. Choose a fresh run ID if one already exists. If activation is blocked, use `.\.venv\Scripts\python.exe` directly.

### Live API evaluation

Copy `.env.example` to `.env` and supply provider API keys using the listed variable names. Confirm access and model aliases before calling paid APIs. Never commit real keys. The formal run used the five aliases below; ensure your local configuration includes all five.

```powershell
python run.py --stage run --models deepseek glm kimi minimax doubao --run-id new-live-01 --seed 42
python run.py --stage grade --judge deepseek --run-id new-live-01
```

`--stage all` combines target calls, grading and reporting. `--stage report --run-id new-live-01` regenerates reports without API calls. To compare two judge prompts, archive both prompts, copy the original raw answers and manifest into a fresh run directory, set the new run ID in that manifest, activate the revised judge prompt and grade the copied raw answers. Keep the original dataset hash and target configuration unchanged. Never overwrite a completed graded run.

### Offline comparison and visualization

The archive includes the current live run, identifier-masked historical runs and reference labels. Recompute the offline comparison under a fresh filename (the archived comparison is intentionally not overwritten):

```powershell
python compare_judges.py --output results/judge_comparison_check.json
python plot_results.py --comparison results/judge_comparison_check.json
```

The comparison reads `results/v2-formal-02/per_item.csv`, `results/v2-formal-02-judge-v2/per_item.csv`, `calibration/v2_ai_reference_scores.csv` and `calibration/v2_human_adjudications.jsonl`. Its default output is `results/judge_comparison.json`, which is already included in this release; use a fresh `--output` path as shown. The plotting script checks the historical comparison's CSV hashes. Figures 1–3 use `results/public-formal-v3/per_item.csv`; figures 4–5 use the archived judge comparison. It writes the five images to `docs/figures/`. Both scripts support `--help` and require no API calls. The supplied calibration labels are not a complete human ground-truth dataset. `calibrate_judge.py` is available for a future genuine human annotation study.

Offline score comparison and plotting reproduce the reported statistics from the included current and identifier-masked historical records without APIs. SHA-256 values refer to the released files; historical private artifacts are not distributed. Do not interpret the archived historical answers, token counts or latencies as outputs from the renamed prompts. The current run uses the public wording directly; changes from the historical run cannot isolate the effect of masking, model version or sampling variability. Use a fresh run ID for new experiments. New local results and calibration files are ignored by default; preserve the released archive unchanged.

## 7. Limitations and next steps

This is a small single-turn diagnostic pilot, not a validated general leaderboard or tool-using agent benchmark. Two targets reach the ceiling, supported controls are easy in this sample, and independent expert annotation and unseen-task validation remain future work. The second AI review was not strictly blind; DeepSeek also judges its own ten answers. Repeated judge runs would help characterize scoring stability. The current run has no independent judge validation; one explicit score/explanation inconsistency remains flagged in the report. Future work should retain matched controls while expanding the challenge set to harder multi-step evidence reasoning, counterfactuals and experimental decisions.

**Run-to-run variability.** DeepSeek passed 3/5 pairs (60%) in the historical run and 5/5 (100%) in the current public-dataset run. The historical and current inputs differ in identifier wording, and the runs were not designed as controlled replicates. The change cannot be attributed solely to sampling variability, masking, a provider-side update or model learning; no answer leakage was demonstrated. Repeated independent calls under fixed input and model settings are needed to estimate reasoning consistency. The current complete run is reported regardless of whether its scores are higher or lower than the historical results.

The scenarios are reconstructed/hypothetical rather than verified experimental findings. The public derivative uses neutral identifiers, but identifier masking does not guarantee that underlying research cannot be recognized. Never commit raw API keys or unreleased private outputs.
