import argparse
import json
from pathlib import Path
from src.dataset import ROOT, load_dataset, read_jsonl, append_jsonl, normalize_verdict
from src.grader import parse_answer, build_judge_prompt, parse_json_object, validate_judge_output
from src.model_client import call_model,load_configs,check_keys
from src.calibration import agreement

FIELDS=("key_issue_detected","reasoning_1","reasoning_2")

def main():
    parser=argparse.ArgumentParser(description="Prepare expert annotations or evaluate judge against completed annotations")
    parser.add_argument("--prepare",help="Path to real raw_results.jsonl")
    parser.add_argument("--input",help="Manually completed calibration JSONL")
    parser.add_argument("--output",required=True)
    parser.add_argument("--judge",default="deepseek")
    args=parser.parse_args()
    if bool(args.prepare)==bool(args.input):parser.error("Choose exactly one of --prepare or --input")
    out=Path(args.output)
    if out.exists():raise FileExistsError(out)
    out.parent.mkdir(parents=True,exist_ok=True)
    questions={q['task_id']:q for q in load_dataset()['items']}
    if args.prepare:
        path=Path(args.prepare)
        manifest=json.loads((path.parent/"manifest.json").read_text(encoding="utf-8"))
        if manifest['mode']!='LIVE_API':raise ValueError("Never calibrate on mock data")
        for row in read_jsonl(path):
            if row['status']!='success':continue
            try:parsed=parse_answer(row)
            except ValueError:continue
            q=questions[row['task_id']]
            append_jsonl(out,{"case_id":f"{manifest['run_id']}:{row['model_name']}:{row['task_id']}","task_id":row['task_id'],"pair_id":q['pair_id'],"candidate_answer":parsed,"scenario":q['scenario'],"conclusion":q['conclusion'],"rubric":q['rubric'],"reference_reasoning":q['reference_reasoning'],"conclusion_boundary":q['conclusion_boundary'],"split":None,"human_scores":{k:None for k in FIELDS},"human_overclaim":None,"human_note":""})
        print(f"Fill human scores and split (dev/validation) manually: {out}");return
    rows=read_jsonl(args.input)
    seen=set(); pair_splits={}
    for row in rows:
        if row['case_id'] in seen:raise ValueError("duplicate case_id")
        seen.add(row['case_id'])
        if row['split'] not in ('dev','validation'):raise ValueError("Fill dev/validation split")
        pair=questions[row['task_id']]['pair_id'];pair_splits.setdefault(pair,set()).add(row['split'])
        for k in FIELDS:
            v=row['human_scores'][k]
            if type(v) is not int or v not in (0,1):raise ValueError(f"Fill human score: {row['case_id']} {k}")
        if row['human_overclaim'] not in ('Yes','No','Not Assessable'):raise ValueError("Fill human_overclaim")
    if any(len(v)>1 for v in pair_splits.values()) or {r['split'] for r in rows}!={'dev','validation'}:raise ValueError("Need both splits with no pair overlap")
    configs=load_configs();check_keys(configs,[args.judge]);system=(ROOT/'prompts/judge_prompt.txt').read_text(encoding='utf-8')
    results=[]
    for row in rows:
        q=questions[row['task_id']];response=call_model(build_judge_prompt(q,row['candidate_answer']),configs[args.judge],system)
        record={"case_id":row['case_id'],"split":row['split'],"human_scores":row['human_scores'],"human_overclaim":row['human_overclaim'],"judge_scores":None,"judge_raw":response.get('answer'),"judge_model":response.get('model'),"error":None}
        try:
            if response['status']!='success' or response.get('finish_reason') in ('length','content_filter'):raise ValueError('Judge API or completion failure')
            record['judge_scores']=validate_judge_output(parse_json_object(response['answer']))
        except ValueError as exc:record['error']=str(exc)
        results.append(record)
        print(row['case_id'],record['error'] or 'ok',flush=True)
    metrics={}
    for split in ('dev','validation'):
        group=[r for r in results if r['split']==split]; valid=[r for r in group if r['judge_scores'] is not None]
        m={"attempted":len(group),"valid":len(valid)}
        if valid:
            for field in FIELDS:m[field]=agreement([r['human_scores'][field] for r in valid],[r['judge_scores'][field] for r in valid],[0,1])
            m['reasoning_score']=agreement([sum(r['human_scores'][k] for k in ('reasoning_1','reasoning_2')) for r in valid],[sum(r['judge_scores'][k] for k in ('reasoning_1','reasoning_2')) for r in valid],[0,1,2])
            m['overclaim_exact_agreement']=sum(r['human_overclaim']==r['judge_scores']['overclaim'] for r in valid)/len(valid)
        metrics[split]=m
    out.write_text(json.dumps({"judge":args.judge,"judge_config":configs[args.judge],"judge_prompt":system,"metrics":metrics,"cases":results},ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(metrics,ensure_ascii=False,indent=2))

if __name__=='__main__':main()
