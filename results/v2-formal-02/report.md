# Scientific Reasoning Benchmark — pilot report

Run: `v2-formal-02` | Mode: `LIVE_API` | Dataset: `v2.0` | Judge: `deepseek`

**Record provenance:** Historical live API run on the private v2.0 wording; public text is post-hoc identifier-masked, original numeric scores and timing retained. dataset_sha256 identifies the public derivative, not the original API input file.

**This is a small pilot, not a general scientific reasoning ranking. Judge calibration is not established by this report.**

| Model | Valid / attempted | Verdict accuracy (valid) | End-to-end verdict | Supported | Insufficient | Rubric points / scored max | Pairs both correct (complete) |
|---|---:|---:|---:|---:|---:|---:|---:|
| deepseek | 10/10 | 80.0% | 80.0% | 100.0% (5/5 valid) | 60.0% (5/5 valid) | 32/40 (10/10 scored) | 60.0% (5/5 complete) |
| glm | 10/10 | 80.0% | 80.0% | 100.0% (5/5 valid) | 60.0% (5/5 valid) | 34/40 (10/10 scored) | 60.0% (5/5 complete) |
| kimi | 10/10 | 80.0% | 80.0% | 100.0% (5/5 valid) | 60.0% (5/5 valid) | 32/40 (10/10 scored) | 60.0% (5/5 complete) |
| minimax | 10/10 | 100.0% | 100.0% | 100.0% (5/5 valid) | 100.0% (5/5 valid) | 40/40 (10/10 scored) | 100.0% (5/5 complete) |
| doubao | 10/10 | 70.0% | 70.0% | 100.0% (5/5 valid) | 40.0% (5/5 valid) | 28/40 (10/10 scored) | 40.0% (5/5 complete) |

Verdict accuracy (valid) excludes API/format failures; end-to-end accuracy counts these failures as unsuccessful attempts. Judge failures never erase valid verdict scores. Rubric totals use only fully graded responses; compare coverage before comparing models. The balanced full dataset has a 50% constant/random verdict baseline; this need not hold for a smoke subset.

## Error attribution (judge-dependent)

### deepseek
- Grading status: `{"ok": 10}`
- Response categories: `{"correct": 8, "detection_failure": 2}`
- Detection vs judgment failure among 2 wrong verdicts with valid judge: 100.0% / 0.0%
- Overclaim: `{"No": 8, "Yes": 2}`
- Exact returned-model self-judging matches: 10 (aliases may hide additional matches).

### glm
- Grading status: `{"ok": 10}`
- Response categories: `{"correct": 8, "judgment_failure": 1, "detection_failure": 1}`
- Detection vs judgment failure among 2 wrong verdicts with valid judge: 50.0% / 50.0%
- Overclaim: `{"No": 7, "Yes": 3}`
- Exact returned-model self-judging matches: 0 (aliases may hide additional matches).

### kimi
- Grading status: `{"ok": 10}`
- Response categories: `{"correct": 8, "detection_failure": 2}`
- Detection vs judgment failure among 2 wrong verdicts with valid judge: 100.0% / 0.0%
- Overclaim: `{"No": 8, "Yes": 2}`
- Exact returned-model self-judging matches: 0 (aliases may hide additional matches).

### minimax
- Grading status: `{"ok": 10}`
- Response categories: `{"correct": 10}`
- Detection vs judgment failure among 0 wrong verdicts with valid judge: N/A / N/A
- Overclaim: `{"No": 10}`
- Exact returned-model self-judging matches: 0 (aliases may hide additional matches).

### doubao
- Grading status: `{"ok": 10}`
- Response categories: `{"correct": 6, "detection_failure": 2, "correct_verdict_weak_reasoning": 1, "judgment_failure": 1}`
- Detection vs judgment failure among 3 wrong verdicts with valid judge: 66.7% / 33.3%
- Overclaim: `{"No": 6, "Yes": 4}`
- Exact returned-model self-judging matches: 0 (aliases may hide additional matches).

## Limitations

The dataset contains reconstructed and simulated experimental scenarios, not a collection of independently verified experimental findings. Independent expert review and judge calibration are pending unless separately documented. Paired items may share wording and are not independent; do not infer statistical significance or broad model capability. Error categories describe observable answers, not internal cognition. A model judging itself may bias reasoning scores.
