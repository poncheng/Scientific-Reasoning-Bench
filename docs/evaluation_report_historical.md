# Scientific Reasoning Bench v2.0 — Evaluation Report

**Study type:** small diagnostic pilot and internal judge-regression experiment  
**Target runs:** `v2-formal-02` (Judge V1), `v2-formal-02-judge-v2` (Judge V2)  
**Scope:** plant molecular and cell biology; 10 questions, 5 matched pairs, 5 target models, 50 candidate answers.

> **Release note:** This report describes the historical v2.0 experiment. The distributed v2.0-public.1 dataset and archived textual outputs have been identifier-masked after evaluation. The numerical results are unchanged; no new target or judge API calls were made for this release.

## 1. Executive summary / 核心结论

- The benchmark is designed to assess evidence-sensitive scientific skepticism: identifying insufficient evidence without rejecting conclusions supported by the available evidence. The Insufficient item is the primary reasoning challenge; its matched Supported item serves as a control against indiscriminate doubt.
- **Pair accuracy, the primary verdict-level metric, was 16/25 (64%).** Across five models and five matched pairs, 16 model–pair instances had both verdicts correct; the other nine accepted both conclusions. Insufficient accuracy was 16/25 (64%), false acceptance was 9/25 (36%), and false rejection on Supported controls was 0/25 (0%). Overall item accuracy was 41/50 (82%) across all 50 valid responses. The equality of pair and Insufficient accuracy in this run follows from perfect Supported accuracy; it is not a general property of the metric. The observed asymmetry is descriptive, not proof of a general acceptance bias.
- Error-driven revision of the DeepSeek judge prompt improved agreement with a **mixed AI-assisted reference** from **193/200 (96.5%) to 198/200 (99.0%)**. Six of seven previously adjudicated scoring disagreements were resolved; one persisted and one new disagreement appeared.
- The same nine incorrect verdicts were reclassified from seven detection failures and two judgment failures to three detection failures and six judgment failures. This illustrates how the judge's interpretation of a rubric can change a diagnostic conclusion even when the target responses are unchanged.
- The primary challenge set has limited resolution at the top: one model solved all five pairs, and one Insufficient item was solved by every model. All five Supported controls were answered correctly by every model. Easy controls are useful by design, but their ceiling limits the ability to detect excessive skepticism. This pilot does not establish a general model ranking or an independently validated judge.

## 2. Dataset and evaluation design

The benchmark contains reconstructed/hypothetical experimental scenarios in Arabidopsis molecular and cell biology, not independently verified experimental findings. Each pair includes one Supported and one Insufficient conclusion. The paired design contrasts a critical evidence condition or conclusion while retaining related context. The Insufficient member tests recognition and reasoning about a gap in the evidence, not whether the underlying scientific claim is false. The Supported member is a matched control: it tests whether skepticism is appropriately bounded when the available evidence supports the stated conclusion, not whether the claim is proven universally true. For example, P01 changes the spatial specificity of photoconversion, while P04 changes the conclusion being evaluated against the same experimental results. The pair is the primary analytical unit; the model answers each member separately, without an instruction to infer the other member’s label. Each item is evaluated independently, with randomized order (seed 42). The candidate sees the experimental results, research conclusion and answer instruction, not the gold verdict or scoring rubric.

| Pair | Items | Evidence reasoning skill |
|---|---|---|
| P01 | Q01–Q02 | Spatial origin of photoconverted proteins |
| P02 | Q03–Q04 | Target-specific normalization of aggregation readouts |
| P03 | Q05–Q06 | Validity of actual immunoprecipitation inputs |
| P04 | Q07–Q08 | Interaction versus functional necessity |
| P05 | Q09–Q10 | Counterfactual reasoning about transcriptional enhancement |

Dataset SHA-256 for the released v2.0-public.1 file: `2a7cc481526501f14fc077eae533de5fb6a275b8436b27cbc392419adb23fb72`. Released manifests use this derivative hash; it is not the hash of the private original input.

### Scoring protocol

Verdict (0/1) is deterministic exact matching after label normalization. Critical Evidence, Reasoning 1 and Reasoning 2 are binary rubric-specific scores assigned by an LLM judge. The sum ranges from 0 to 4. Overclaim (Yes/No/Not Assessable) is reported separately; it does not reduce the four-point score. API errors, invalid outputs and judge failures are reported separately. 

### Primary and diagnostic metrics

**Pair Accuracy (primary verdict-level metric)** = number of pairs with both verdicts correct / number of complete pairs. For this run, every attempted pair is complete. For runs with invalid outputs, report complete-pair coverage and optionally an all-attempted-pair rate (counting incomplete pairs as unsuccessful). Pair correctness is not averaged over the two items: one correct verdict is insufficient for pair success. A classifier that always predicts Supported or always predicts Insufficient achieves 50% item accuracy but 0% pair accuracy on the balanced complete dataset.

**Insufficient Accuracy (primary challenge diagnostic)** = correctly rejected Insufficient items / valid Insufficient items. False acceptance is the complementary error rate: predicting Supported for gold Insufficient. Rubric-level Critical Evidence and Reasoning scores are needed to determine whether a correct rejection was scientifically justified.

**Supported Accuracy (matched-control diagnostic)** = correctly accepted Supported items / valid Supported items. False rejection is the complementary error rate: predicting Insufficient for gold Supported. This is the verdict-level indicator of excessive or unwarranted skepticism; it does not by itself establish why the model rejected the conclusion. It is distinct from the separately scored Overclaim flag.

**Overall Verdict Accuracy (secondary descriptive metric)** is the fraction of correct individual verdicts. Report it alongside, not in place of, paired performance and directional error rates. All labels and rubric definitions remain unchanged.

## 3. Formal benchmark results

Model identifiers are those recorded in the supplied results, not claims about the latest available versions. All rows have 10/10 valid answers and 10/10 graded answers. Judge V1 and V2 scored the same candidate run; target answers were not regenerated for this comparison.

| Target model (returned identifier) | Pair accuracy (primary) | Insufficient (challenge) | Supported (control) | Verdict (overall) | Rubric V1 /40 | Rubric V2 /40 |
|---|---:|---:|---:|---:|---:|---:|
| DeepSeek (`deepseek-flash`) | 3/5 | 3/5 | 5/5 | 8/10 | 32 | 33 |
| GLM (`glm-5.4`) | 3/5 | 3/5 | 5/5 | 8/10 | 34 | 35 |
| Kimi (`kimi-k3`) | 3/5 | 3/5 | 5/5 | 8/10 | 32 | 33 |
| MiniMax (`MiniMax-M4`) | 5/5 | 5/5 | 5/5 | 10/10 | 40 | 40 |
| Doubao (`doubao-seed-evolving-latest-version`) | 2/5 | 2/5 | 5/5 | 7/10 | 28 | 30 |
| **Pooled** | **16/25 (64%)** | **16/25 (64%)** | **25/25 (100%)** | **41/50 (82%)** | **166/200** | **171/200** |

![Paired model performance](figures/historical/01_model_performance.png)

![Pair-level performance heatmap](figures/historical/02_pair_heatmap.png)

### Pair-level outcomes

| Outcome (prediction on Insufficient / Supported member) | Count /25 | Interpretation |
|---|---:|---|
| Insufficient / Supported | 16 (64%) | Both verdicts correct; evidence-sensitive discrimination |
| Supported / Supported | 9 (36%) | False acceptance; insufficient evidence not rejected |
| Insufficient / Insufficient | 0 (0%) | False rejection on the matched control; potential excessive skepticism |
| Supported / Insufficient | 0 (0%) | Both verdicts wrong; reversed evidence distinction |

Thus the false-acceptance rate is 36% and the false-rejection rate is 0%. The 25 model–pair instances are repeated evaluations of five underlying pairs, not 25 independent scientific problems. The absence of false rejection is an observation on these controls and does not prove the absence of excessive skepticism in more challenging settings.

| Pair | Both verdicts correct /5 | False acceptances /5 | False rejections /5 |
|---|---:|---:|---:|
| P01 | 1 | 4 | 0 |
| P02 | 4 | 1 | 0 |
| P03 | 2 | 3 | 0 |
| P04 | 5 | 0 | 0 |
| P05 | 4 | 1 | 0 |

The paired analysis identifies P01 and P03 as the principal challenge cases: together they account for seven of the nine failures. Supported controls were all passed, so the observed pair failures arise exclusively from incorrect acceptance of Insufficient conclusions. The individual-item metric (82%) obscures this weakness relative to pair accuracy (64%).

### Model response latency

![Model response latency](figures/historical/03_response_latency.png)

| Target model | Mean (s) | Median (s) |
|---|---:|---:|
| DeepSeek | 8.71 | 5.91 |
| GLM | 15.95 | 11.98 |
| MiniMax | 18.22 | 15.48 |
| Kimi | 33.87 | 28.43 |
| Doubao | 42.96 | 30.73 |

The values summarize full-response API latency for ten target answers per model from the original run; judge time is excluded. Latency includes generation and API/network overhead and is not a measurement of time to first token or tokens per second. The sample is small and provider load, output length and network conditions were not controlled.

### Rubric and claim-scope diagnostics

| Metric | Judge V1 | Judge V2 |
|---|---:|---:|
| Verdict correctness | 41/50 | 41/50 |
| Critical Evidence points | 42/50 | 47/50 |
| Reasoning 1 points | 42/50 | 42/50 |
| Reasoning 2 points | 41/50 | 41/50 |
| Total rubric points | 166/200 (83%) | 171/200 (85.5%) |
| Overclaim Yes | 11/50 | 11/50 |
| Full-rubric-score answers | 40/50 | 41/50 |

The five-point rubric increase is a change in judge scoring, **not** an improvement in target model ability. Verdict accuracy is unchanged because it is computed separately. The count of overclaims is unchanged, but the identities of the flagged answers changed (Doubao Q06 removed; Doubao Q02 added). A full-rubric-score answer can still have an overclaim.

### Item-level difficulty

| Item | Gold verdict | Correct target models /5 |
|---|---|---:|
| Q01 | Insufficient | 1 |
| Q02 | Supported | 5 |
| Q03 | Insufficient | 4 |
| Q04 | Supported | 5 |
| Q05 | Insufficient | 2 |
| Q06 | Supported | 5 |
| Q07 | Insufficient | 5 |
| Q08 | Supported | 5 |
| Q09 | Insufficient | 4 |
| Q10 | Supported | 5 |

All five Supported controls and one of five Insufficient challenges were solved by every target model. This is not inherently a defect of the control design: the purpose of a Supported control is to prevent indiscriminate skepticism from appearing to be successful reasoning. However, ceiling performance on all controls limits their ability to detect overly skeptical judgments on less straightforward supported conclusions. Q01 and Q05 account for seven of the nine incorrect verdicts. One model solved all five Insufficient challenges, so harder challenge pairs are needed to measure performance beyond this ceiling. With only five target models and ten items, these are descriptive difficulty observations, not validated psychometric discrimination statistics. Future work should retain matched controls while adding multi-step, quantitative counterfactual and experimental-decision challenges and scientifically supported but less obvious controls. The observed 36-percentage-point class gap could reflect the intentional challenge/control asymmetry, uneven difficulty or wording cues; it should not alone be interpreted as evidence of a universal model bias.

## 4. Judge reliability and error-driven optimization

### Workflow

1. Grade the 50 stored candidate answers with Judge V1 (DeepSeek).
2. Review the same answers with ChatGPT as a second AI reviewer. This was not strictly blind: earlier baseline outputs had been seen.
3. Identify seven scoring discrepancies in six answers. The benchmark author explicitly confirmed agreement with the ChatGPT scores on these seven dimensions. The other scores remain AI-assisted reference labels, not human gold labels.
4. Revise the judge system prompt: separate evidence identification from scientific inference and verdict correctness, clarify semantic equivalents and comparisons, distinguish association from direct binding and hypotheses from demonstrated mechanisms, and require evidence-linked explanations.
5. Regrade the same stored answers using the revised prompt and compare with the fixed mixed reference. The originally planned pair-based development/validation split was not maintained as a held-out validation design because adjudications from both groups informed the prompt. All results here are internal regression results.

### Agreement with mixed reference

Each of 50 answers contributes three binary rubric scores and one categorical Overclaim label (200 judge decisions). Verdict is excluded. Exact agreement is the proportion of matching labels. The mixed reference is fixed across both judge runs; human adjudications override AI scores only on the seven explicitly reviewed dimensions.

| Metric | V1 | V2 | Change |
|---|---:|---:|---:|
| Critical Evidence | 44/50 (88%) | 49/50 (98%) | +10 pp |
| Critical Evidence Cohen's kappa | 0.359 | 0.790 | +0.431 |
| Critical Evidence MAE | 0.12 | 0.02 | −0.10 |
| Reasoning 1 | 50/50 (100%) | 50/50 (100%) | 0 pp |
| Reasoning 2 | 50/50 (100%) | 50/50 (100%) | 0 pp |
| Overclaim | 49/50 (98%) | 49/50 (98%) | 0 pp |
| Overall item-dimension agreement | 193/200 (96.5%) | 198/200 (99%) | +2.5 pp |
| All four judge decisions match | 44/50 (88%) | 48/50 (96%) | +8 pp |
| Agreement on adjudicated dimensions | 0/7 | 6/7 (85.7%) | +6 cases |

![Judge prompt regression results](figures/historical/04_judge_optimization.png)

Of the seven known mismatches, six were repaired (85.7%); of the 193 initially matching decisions, one became a new disagreement (1/193, approximately 0.52%). These are reference-relative correction and regression rates, not population-level accuracy estimates. High agreement may also reflect class imbalance and shared AI judgments. The author ran the offline comparison on both actual local CSVs and supplied its JSON output, confirming the reported values and per-dimension MAE (binary fields only) and Cohen's kappa against the mixed reference. These are not human–AI reliability metrics.

### Human-adjudicated dimensions

| Target | Item | Dimension | V1 | Human | V2 |
|---|---|---|---|---|---|
| DeepSeek | Q01 | Critical Evidence | 0 | 1 | 1 |
| GLM | Q01 | Critical Evidence | 0 | 1 | 1 |
| Kimi | Q01 | Critical Evidence | 0 | 1 | 1 |
| DeepSeek | Q05 | Critical Evidence | 0 | 1 | 0 |
| Doubao | Q06 | Critical Evidence | 0 | 1 | 1 |
| Doubao | Q06 | Overclaim | Yes | No | No |
| Doubao | Q09 | Critical Evidence | 0 | 1 | 1 |

### Representative cases

**Q01 — evidence identification is not correct inference.** GLM explicitly describes conversion of all existing nuclear Protein A-Dendra2, but interprets this as specifically labeling nucleolar molecules. V2 credits the experimental fact and withholds the two reasoning points. The erroneous Supported verdict is unchanged. This is a clearer output-level diagnosis than treating the entire answer as zero.

**Q06 — semantic equivalence and claim scope.** Doubao describes equal soluble IP input abundance. In this scenario, soluble input refers to the measured supernatant. V2 accepts it as equivalent evidence and no longer treats the phrase physical association as an assertion of direct molecular binding. Both changes match the author's adjudication.

**Q05 — remaining rubric ambiguity.** DeepSeek mentions pre-centrifugation abundance and association in the soluble co-IP system, but does not explicitly compare pre-spin measurement with post-spin IP input. V2 still gives Critical Evidence zero, whereas the author gives one. The original rubric requires the comparison; this is an unresolved interpretation boundary rather than unambiguous proof of a judge defect. Do not change the rubric retroactively without versioning and re-evaluation.

**Q02 — new Overclaim disagreement.** V2 flags Doubao's explanation contrasting return of labeled proteins with degradation and synthesis of replacement molecules. The experimental result rules out an exclusively new-synthesis explanation for red fluorescence but not concurrent turnover. V2 does not flag similar phrasing from GLM. This is a candidate consistency issue and has not been human-adjudicated. It remains a disagreement, not a confirmed new judge error.

## 5. Error attribution changes

The classification implemented by the pipeline is operational: a wrong verdict with CE=0 is a detection failure; a wrong verdict with CE=1 is a judgment failure. A correct verdict with missing rubric credit is `correct_verdict_weak_reasoning`; full credit is `correct`, irrespective of Overclaim. The categories describe observed answer content under a particular judge and cannot establish the model's internal reasoning process.

| Wrong-verdict subtype | V1 | V2 |
|---|---:|---:|
| Detection failure | 7/9 (77.8%) | 3/9 (33.3%) |
| Judgment failure | 2/9 (22.2%) | 6/9 (66.7%) |

![Change in error attribution](figures/historical/05_error_attribution.png)

Four wrong answers move from detection to judgment failure (DeepSeek Q01, GLM Q01, Kimi Q01 and Doubao Q09). The diagnostic emphasis therefore shifts from missing evidence to failure to use identified evidence. This motivates testing targeted approaches such as structured evidence extraction versus counterfactual analysis; no target-model improvement has yet been tested. Better agreement with the reference on these cases does not establish a generally correct causal diagnosis.

## 6. Limitations and next steps

- Ten questions and five correlated pairs are too few for broad capability rankings or reliable generalization. The data are reconstructed/simulated and not independently expert-validated; one model reaches a ceiling.
- The reference is mostly AI-generated, with only seven individual dimension-level judgments explicitly confirmed by the benchmark author. There is no independent full human annotation, no inter-expert consensus and no independent held-out evaluation. The 7-case correction metric is selected on prior disagreement and is development-exposed.
- DeepSeek judges its own ten target answers; possible self-preference was not controlled. The second judge was also exposed to previous findings. A single regrade does not separate prompt effects from judge sampling variability or provider-side changes.
- The target protocol is single-turn scientific evidence evaluation, not a multi-step tool-using agent benchmark. The project demonstrates transferable evaluation infrastructure, not agent execution coverage.
- The proposed next study should add unseen matched pairs, prioritize harder Insufficient challenges while retaining controls that can detect excessive skepticism, assess alternative explanations and minimal discriminating experiments, use independent human labels on a defined subset, and test judge stability over repeated runs. Pair accuracy and both directional error rates should remain central, with difficulty characterized separately for challenges and controls.

## 7. Evidence and reproducibility notes

The released archive contains all three historical formal runs, the two judge prompt snapshots, AI reference scores and seven targeted human adjudications. The complete baseline and updated CSVs and raw records are included in identifier-masked form. The private archive was checked for byte-identical baseline and updated raw results before transformation. The public `compare_judges.py` comparison validates aligned cases, identical released candidate answers, score validity and input hashes. All reported metrics were recomputed against the released tables. `plot_results.py` uses the verified comparison to regenerate five figures without API calls. Use a new comparison output filename to preserve the archived comparison. The released hashes verify released bytes; they do not certify that the anonymized wording was submitted to the original APIs. No historical scores, latency or token counts were re-estimated. See [release notes](release_notes.md).

Identifier masking is limited to selected research-specific names and is not a guarantee of research confidentiality. The full experimental design and technical context remain visible. Do not commit `.env` or API credentials.
