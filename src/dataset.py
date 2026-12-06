import json
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]
DATASET = ROOT / "data/science_reasoning_benchmark_v2.0.json"
LABELS = {"SUPPORTED": "Supported", "INSUFFICIENT_EVIDENCE": "Insufficient", "Supported": "Supported", "Insufficient": "Insufficient"}
DIMENSIONS = ["Verdict", "Critical Evidence", "Reasoning 1", "Reasoning 2"]

def normalize_verdict(value):
    if not isinstance(value, str) or value.strip() not in LABELS:
        raise ValueError("invalid verdict")
    return LABELS[value.strip()]

def load_dataset(path=DATASET):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    questions = data["items"]
    if not questions:
        raise ValueError("empty dataset")
    seen = set()
    pairs = {}
    for q in questions:
        for key in ("task_id", "pair_id", "scenario", "conclusion", "question", "critical_evidence", "reference_reasoning", "conclusion_boundary"):
            if not isinstance(q.get(key), str) or not q[key].strip():
                raise ValueError(f"Missing/invalid {key}: {q.get('task_id')}")
        if q["task_id"] in seen:
            raise ValueError("duplicate task_id")
        seen.add(q["task_id"])
        label = normalize_verdict(q["gold_verdict"])
        pairs.setdefault(q["pair_id"], []).append(label)
        if [r["dimension"] for r in q["rubric"]] != DIMENSIONS or any(type(r["points"]) is not int or r["points"] != 1 or not r["criterion"].strip() for r in q["rubric"]) or q["max_score"] != 4:
            raise ValueError(f"Invalid four-point rubric: {q['task_id']}")
    if any(Counter(v) != Counter(["Supported", "Insufficient"]) for v in pairs.values()):
        raise ValueError("Each pair must contain one of each label")
    if data["metadata"]["count"] != len(questions):
        raise ValueError("metadata count mismatch")
    return data

def build_prompt(q):
    return f"Experimental Results:\n{q['scenario']}\n\nResearch Conclusion:\n{q['conclusion']}\n\n{q['question']}"

def read_jsonl(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]

def append_jsonl(path, row):
    with Path(path).open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False, allow_nan=False) + "\n")
