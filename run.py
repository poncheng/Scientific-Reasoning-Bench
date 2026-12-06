import argparse
import hashlib
import json
import random
from datetime import datetime, timezone
from pathlib import Path
from src.dataset import ROOT, DATASET, load_dataset, read_jsonl, build_prompt, normalize_verdict
from src.model_client import load_configs, check_keys, call_model
from src.runner import run_benchmark
from src.grader import grade_all
from src.report import generate_report

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def write_json(path,obj):
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))

def mock_adapter(questions):
    # Deterministic fixture, never a real evaluation. Exact candidate and judge output.
    mapping = {build_prompt(q):q for q in questions}
    def mock(prompt,config,system):
        if prompt in mapping:
            q=mapping[prompt]
            answer={"verdict":normalize_verdict(q["gold_verdict"]),"reasoning":q["reference_reasoning"]}
        else:
            answer={"key_issue_detected":1,"reasoning_1":1,"reasoning_2":1,"overclaim":"No","judge_explanation":"MOCK fixture only"}
        return {"model":config["model"],"question":prompt,"answer":json.dumps(answer,ensure_ascii=False),"finish_reason":"stop","prompt_tokens":None,"completion_tokens":None,"total_tokens":None,"latency":0,"status":"success","error":None}
    return mock

def main():
    parser=argparse.ArgumentParser(description="Run or grade the scientific reasoning pilot")
    parser.add_argument("--stage",choices=["all","run","grade","report","validate"],default="all")
    parser.add_argument("--models",nargs="+",default=None)
    parser.add_argument("--judge",default=None,help="Model alias from configs/models.json")
    parser.add_argument("--run-id",default=None)
    parser.add_argument("--seed",type=int,default=42)
    parser.add_argument("--limit",type=int,default=None,help="Number of questions per model, for smoke testing")
    parser.add_argument("--mock",action="store_true",help="Offline fake fixture; never use as evidence")
    args=parser.parse_args()
    data=load_dataset(); questions=data["items"]
    if args.stage=="validate":
        print(f"Dataset OK: {data['metadata']['version']}, {len(questions)} items");return
    if args.limit is not None and not 1<=args.limit<=len(questions):parser.error("--limit outside dataset range")
    configs=load_configs(); judge=args.judge or read_json(ROOT/"configs/judge.json")["model_name"]
    names=args.models or list(configs)
    if len(set(names))!=len(names) or any(n not in configs for n in names) or judge not in configs:parser.error("Unknown or duplicate model alias")
    run_id=args.run_id or ("mock-" if args.mock else "run-")+datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S-%f")
    if not run_id or any(c not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_" for c in run_id):parser.error("Invalid run id")
    directory=ROOT/"results"/run_id
    rawfile=directory/"raw_results.jsonl"; gradedfile=directory/"graded_results.jsonl"; manifestfile=directory/"manifest.json"
    evpath=ROOT/"prompts/evaluation_prompt.txt"; jpath=ROOT/"prompts/judge_prompt.txt"
    if args.stage in ("all","run"):
        if not args.mock:check_keys(configs,names+([judge] if args.stage=="all" else []))
        directory.mkdir(parents=True,exist_ok=False)
        ordered=list(questions);random.Random(args.seed).shuffle(ordered);ordered=ordered[:args.limit] if args.limit else ordered
        manifest={"run_id":run_id,"mode":"MOCK_NOT_REAL" if args.mock else "LIVE_API","dataset_version":data['metadata']['version'],"dataset_sha256":sha(DATASET),"seed":args.seed,"question_order":[q['task_id'] for q in ordered],"models":names,"model_configs":{n:configs[n] for n in names},"evaluation_prompt":evpath.read_text(encoding="utf-8"),"created_at_utc":datetime.now(timezone.utc).isoformat()}
        if data["metadata"].get("release"):
            manifest["dataset_release"] = data["metadata"]["release"]
        write_json(manifestfile,manifest)
        adapter=mock_adapter(questions) if args.mock else call_model
        run_benchmark(questions,configs,names,manifest["evaluation_prompt"],rawfile,adapter,args.seed,args.limit)
    else:
        if not args.run_id:parser.error("--run-id required for grade/report")
        manifest=read_json(manifestfile)
        if manifest["dataset_sha256"]!=sha(DATASET):raise ValueError("Dataset differs from original run")
        if args.mock and manifest["mode"]!="MOCK_NOT_REAL":raise ValueError("Cannot mock-grade live run")
    if args.stage in ("all","grade"):
        if gradedfile.exists():raise FileExistsError("Graded results already exist; preserve original run and use a new run ID for another evaluation")
        raw=read_jsonl(rawfile)
        expected={(n,q) for n in manifest["models"] for q in manifest["question_order"]}
        actual={(r["model_name"],r["task_id"]) for r in raw}
        if len(raw)!=len(actual) or actual!=expected:raise ValueError("Raw run is incomplete or has duplicate rows; preserve it and start a new run")
        is_mock=manifest["mode"]=="MOCK_NOT_REAL"
        if not is_mock:check_keys(configs,[judge])
        manifest.update(judge_name=judge,judge_config=configs[judge],judge_prompt=jpath.read_text(encoding="utf-8"))
        write_json(manifestfile,manifest)
        adapter=mock_adapter(questions) if is_mock else call_model
        grade_all(questions,raw,configs[judge],manifest["judge_prompt"],gradedfile,adapter)
    if args.stage in ("all","grade","report"):
        rows=read_jsonl(gradedfile)
        expected={(n,q) for n in manifest["models"] for q in manifest["question_order"]}
        if len(rows)!=len(expected) or {(r["model_name"],r["task_id"]) for r in rows}!=expected:raise ValueError("Incomplete grading; report not generated")
        generate_report(rows,questions,directory,manifest)
    print(f"Outputs: {directory}")

if __name__=="__main__":
    main()
