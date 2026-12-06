import csv
import json
from collections import Counter
from .dataset import normalize_verdict

def rate(rows,key):
    values = [r[key] for r in rows if r.get(key) is not None]
    return sum(values)/len(values) if values else None

def summarize(rows,questions):
    labels = {q["task_id"]:normalize_verdict(q["gold_verdict"]) for q in questions}
    groups = {}
    for r in rows:
        groups.setdefault(r["model_name"],[]).append(r)
    summary = []
    for name,group in groups.items():
        valid = [r for r in group if r.get("verdict_score") is not None]
        scored = [r for r in group if r.get("rubric_score") is not None]
        support = [r for r in group if labels[r["task_id"]] == "Supported"]
        insufficient = [r for r in group if labels[r["task_id"]] == "Insufficient"]
        pairs = {}
        for r in group:
            pairs.setdefault(r["pair_id"],[]).append(r)
        complete_pairs = [v for v in pairs.values() if len(v)==2 and all(r.get("verdict_score") is not None for r in v)]
        error_counts = Counter(r["error_type"] for r in scored)
        d = {"model_name":name,"attempted":len(group),"valid_verdicts":len(valid),"rubric_scored":len(scored),"verdict_accuracy_valid":rate(group,"verdict_score"),"verdict_accuracy_all_attempts":sum(r["verdict_score"] for r in valid)/len(group),"supported_accuracy_valid":rate(support,"verdict_score"),"insufficient_accuracy_valid":rate(insufficient,"verdict_score"),"supported_valid":sum(r.get("verdict_score") is not None for r in support),"supported_attempted":len(support),"insufficient_valid":sum(r.get("verdict_score") is not None for r in insufficient),"insufficient_attempted":len(insufficient),"rubric_mean_out_of_4":rate(group,"rubric_score"),"rubric_points":sum(r["rubric_score"] for r in scored),"rubric_possible_scored":4*len(scored),"rubric_possible_all":4*len(group),"key_issue_rate":rate(group,"key_issue_detected"),"reasoning_mean_out_of_2":rate(group,"reasoning_score"),"pair_accuracy_complete":sum(all(r["verdict_score"]==1 for r in v) for v in complete_pairs)/len(complete_pairs) if complete_pairs else None,"complete_pairs":len(complete_pairs),"attempted_pairs":len(pairs),"status_counts":dict(Counter(r["grading_status"] for r in group)),"error_counts":dict(error_counts),"overclaim_counts":dict(Counter(r["overclaim"] for r in scored)),"self_judged_count":sum(r.get("judge_model") is not None and r.get("judge_model")==r.get("model") for r in group)}
        wrong = error_counts["detection_failure"]+error_counts["judgment_failure"]
        d["wrong_verdicts_with_valid_judge"]=wrong
        d["detection_failure_fraction"]=error_counts["detection_failure"]/wrong if wrong else None
        d["judgment_failure_fraction"]=error_counts["judgment_failure"]/wrong if wrong else None
        summary.append(d)
    return summary

def pct(x):
    return "N/A" if x is None else f"{100*x:.1f}%"

def generate_report(rows,questions,directory,manifest):
    summary = summarize(rows,questions)
    (directory/"summary.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
    fields = ["model_name","model","task_id","pair_id","gold_verdict","verdict","verdict_score","key_issue_detected","reasoning_1","reasoning_2","reasoning_score","rubric_score","overclaim","error_type","grading_status","grading_error","latency","total_tokens","answer","judge_explanation"]
    for name,records in [("per_item.csv",rows),("error_cases.csv",[r for r in rows if r["error_type"]!="correct"])]:
        with (directory/name).open("w",encoding="utf-8-sig",newline="") as f:
            writer=csv.DictWriter(f,fieldnames=fields,extrasaction="ignore");writer.writeheader();writer.writerows(records)
    lines=["# Scientific Reasoning Benchmark — pilot report","",f"Run: `{manifest['run_id']}` | Mode: `{manifest['mode']}` | Dataset: `{manifest['dataset_version']}` | Judge: `{manifest.get('judge_name','N/A')}`", "", "**This is a small pilot, not a general scientific reasoning ranking. Judge calibration is not established by this report.**", "", "| Model | Valid / attempted | Verdict accuracy (valid) | End-to-end verdict | Supported | Insufficient | Rubric points / scored max | Pairs both correct (complete) |", "|---|---:|---:|---:|---:|---:|---:|---:|"]
    if manifest.get("record_provenance"):
        lines[4:4] = [f"**Record provenance:** {manifest['record_provenance']}", ""]
    for d in summary:
        lines.append(f"| {d['model_name']} | {d['valid_verdicts']}/{d['attempted']} | {pct(d['verdict_accuracy_valid'])} | {pct(d['verdict_accuracy_all_attempts'])} | {pct(d['supported_accuracy_valid'])} ({d['supported_valid']}/{d['supported_attempted']} valid) | {pct(d['insufficient_accuracy_valid'])} ({d['insufficient_valid']}/{d['insufficient_attempted']} valid) | {d['rubric_points']}/{d['rubric_possible_scored']} ({d['rubric_scored']}/{d['attempted']} scored) | {pct(d['pair_accuracy_complete'])} ({d['complete_pairs']}/{d['attempted_pairs']} complete) |")
    lines += ["", "Verdict accuracy (valid) excludes API/format failures; end-to-end accuracy counts these failures as unsuccessful attempts. Judge failures never erase valid verdict scores. Rubric totals use only fully graded responses; compare coverage before comparing models. The balanced full dataset has a 50% constant/random verdict baseline; this need not hold for a smoke subset.","", "## Error attribution (judge-dependent)"]
    for d in summary:
        lines += ["", f"### {d['model_name']}", f"- Grading status: `{json.dumps(d['status_counts'])}`", f"- Response categories: `{json.dumps(d['error_counts'])}`", f"- Detection vs judgment failure among {d['wrong_verdicts_with_valid_judge']} wrong verdicts with valid judge: {pct(d['detection_failure_fraction'])} / {pct(d['judgment_failure_fraction'])}",f"- Overclaim: `{json.dumps(d['overclaim_counts'])}`",f"- Exact returned-model self-judging matches: {d['self_judged_count']} (aliases may hide additional matches)."]
    lines += ["", "## Limitations", "", "The dataset contains reconstructed and simulated experimental scenarios, not a collection of independently verified experimental findings. Independent expert review and judge calibration are pending unless separately documented. Paired items may share wording and are not independent; do not infer statistical significance or broad model capability. Error categories describe observable answers, not internal cognition. A model judging itself may bias reasoning scores."]
    (directory/"report.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    return summary
