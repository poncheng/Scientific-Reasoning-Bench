# Current evaluation update (2026-12-07)

The new `public-formal-v3` run directly evaluates the published v2.0-public.1 dataset. It replaces Kimi K3 with Kimi K3.1 Pro for the current five-provider comparison. All seven supplied run artifacts are preserved unchanged. Figures 1–3 and the current report use the new run; figures 4–5 are explicitly historical. The prior evaluation report and figures are archived separately. The dataset and historical judge reference/comparison remain unchanged. The current-run score/explanation inconsistency is documented, not silently corrected. New runs remain ignored by default except the seven explicit current-run files.

---

# Public release v2.0-public.1

## Scope and provenance

This is an identifier-masked derivative of the private v2.0 diagnostic pilot. The dataset schema and logical version remain v2.0 for compatibility; `metadata.release` identifies the public derivative. Study-specific protein and mutant names have been replaced consistently with neutral aliases in the released dataset, prompts embedded in records, archived candidate answers, judge explanations, annotation templates and documentation. Generic assay tags, HSP70, reagent names, organism, experimental design and numeric values were retained for scientific interpretability. The private identifier map and original files are not included. This masking is not a guarantee of anonymity or research confidentiality.

The original three formal run directories are represented by transformed copies, not new model calls. Their historical scores, verdicts, coverage, latency, token usage and timestamps are retained. `LIVE_API` describes the historical origin of those records. The manifest field `dataset_sha256` identifies the released dataset derivative; public hashes were recalculated after masking and should not be confused with original private hashes. A future run uses the released wording and may produce different outputs. The public package supports offline regeneration of historical statistics and figures, not guaranteed exact reproduction of live responses.

## Included data

- Ten items in five matched pairs, full rubrics and question-only JSONL.
- Three historical formal runs: the first formal run, the second formal baseline and the second run regraded with Judge V2.
- AI reference scores and seven explicitly author-adjudicated scoring dimensions. `v2_annotations.jsonl` is an incomplete annotation template, not human ground truth.
- Archived Judge V1 and V2 prompts, with V2 active; evaluation report and five figures.

Older dataset drafts, development smoke/mock/test runs, Python caches, credentials and Git history are excluded. The original private package is not modified. The allowlist in `.gitignore` excludes future run directories by default. Do not copy unreleased files into the public archive. The release has no separately chosen open-source license; select one only after confirming the rights to release the material.

## Offline verification

From the repository root, with dependencies installed:

```powershell
python run.py --stage validate
python -m unittest discover -s tests -v
python run.py --mock --models deepseek --judge deepseek --run-id public-smoke-01
python compare_judges.py --output results/judge_comparison_check.json
python plot_results.py --comparison results/judge_comparison_check.json
```

Use a new smoke run ID and comparison filename if they already exist. Mock responses are deterministic fixtures, not scientific evaluation evidence. The reference is AI-assisted with seven targeted human adjudications; this is development-exposed internal regression, not independent validation.
