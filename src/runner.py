import random
from .dataset import build_prompt, append_jsonl

def run_benchmark(questions, configs, names, system_prompt, output, call_model, seed=42, limit=None):
    ordered = list(questions)
    random.Random(seed).shuffle(ordered)
    if limit is not None:
        ordered = ordered[:limit]
    for name in names:
        for q in ordered:
            result = call_model(build_prompt(q), configs[name], system_prompt)
            row = {**result, "task_id":q["task_id"], "model_name":name}
            append_jsonl(output,row)
            print(f"[TARGET] {name} {q['task_id']}: {row['status']} {row.get('error') or ''}", flush=True)
