import json
import re
from .dataset import normalize_verdict, append_jsonl

class InvalidOutput(ValueError):
    pass

def parse_json_object(raw):
    if not isinstance(raw,str):
        raise InvalidOutput("missing textual answer")
    raw = raw.strip()
    # Accept a single enclosing Markdown JSON fence, not arbitrary prose.
    fence = re.fullmatch(r"```(?:json)?\s*(.*?)\s*```",raw,re.S|re.I)
    if fence:
        raw = fence.group(1)
    try:
        obj = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise InvalidOutput("invalid JSON") from exc
    if not isinstance(obj,dict):
        raise InvalidOutput("expected JSON object")
    return obj

def parse_answer(result):
    if result.get("finish_reason") in ("length","content_filter"):
        raise InvalidOutput("truncated or filtered response")
    obj = parse_json_object(result.get("answer"))
    try:
        verdict = normalize_verdict(obj.get("verdict"))
    except ValueError as exc:
        raise InvalidOutput("invalid candidate verdict") from exc
    reasoning = obj.get("reasoning")
    if not isinstance(reasoning,str) or not reasoning.strip():
        raise InvalidOutput("missing reasoning")
    return {"verdict":verdict,"reasoning":reasoning}

def grade_verdict(question, parsed):
    return int(normalize_verdict(question["gold_verdict"]) == parsed["verdict"])

def build_judge_prompt(q, parsed):
    payload = {k:q[k] for k in ("scenario","conclusion","gold_verdict","critical_evidence","reference_reasoning","conclusion_boundary","rubric")}
    payload["candidate_answer"] = parsed
    return json.dumps(payload,ensure_ascii=False,indent=2)

def validate_judge_output(obj):
    for k in ("key_issue_detected","reasoning_1","reasoning_2"):
        if type(obj.get(k)) is not int or obj[k] not in (0,1):
            raise InvalidOutput(f"invalid {k}")
    if obj.get("overclaim") not in ("Yes","No","Not Assessable"):
        raise InvalidOutput("invalid overclaim")
    if not isinstance(obj.get("judge_explanation"),str) or not obj["judge_explanation"].strip():
        raise InvalidOutput("missing judge explanation")
    return {k:obj[k] for k in ("key_issue_detected","reasoning_1","reasoning_2","overclaim","judge_explanation")}

def classify_error(verdict_score,key_issue_detected,reasoning_score):
    if verdict_score == 1:
        return "correct" if key_issue_detected == 1 and reasoning_score == 2 else "correct_verdict_weak_reasoning"
    return "judgment_failure" if key_issue_detected == 1 else "detection_failure"

def grade_result(q,result,judge_config,judge_system,call_model):
    if q["task_id"] != result["task_id"]:
        raise ValueError("task mismatch")
    out = {**result,"gold_verdict":normalize_verdict(q["gold_verdict"]),"pair_id":q["pair_id"],"verdict":None,"reasoning":None,"verdict_score":None,"key_issue_detected":None,"reasoning_1":None,"reasoning_2":None,"reasoning_score":None,"rubric_score":None,"overclaim":None,"error_type":None,"judge_explanation":None,"judge_raw_answer":None,"judge_model":None,"judge_response":None,"grading_status":"pending","grading_error":None}
    if result.get("status") != "success":
        out.update(grading_status="target_api_error",grading_error=result.get("error"))
        return out
    try:
        parsed = parse_answer(result)
    except InvalidOutput as exc:
        out.update(grading_status="invalid_target_output",grading_error=str(exc))
        return out
    out.update(parsed,verdict_score=grade_verdict(q,parsed))
    try:
        judged = call_model(build_judge_prompt(q,parsed),judge_config,judge_system)
        out.update(judge_raw_answer=judged.get("answer"),judge_model=judged.get("model"),judge_response={k:v for k,v in judged.items() if k != "question"})
        if judged.get("status") != "success":
            out.update(grading_status="judge_error",grading_error=judged.get("error"))
            return out
        if judged.get("finish_reason") in ("length","content_filter"):
            raise InvalidOutput("truncated or filtered judge response")
        scores = validate_judge_output(parse_json_object(judged.get("answer")))
    except InvalidOutput as exc:
        out.update(grading_status="invalid_judge_output",grading_error=str(exc))
        return out
    out.update(scores)
    out["reasoning_score"] = out["reasoning_1"] + out["reasoning_2"]
    out["rubric_score"] = out["verdict_score"] + out["key_issue_detected"] + out["reasoning_score"]
    out["error_type"] = classify_error(out["verdict_score"],out["key_issue_detected"],out["reasoning_score"])
    out["grading_status"] = "ok"
    return out

def grade_all(questions,raw,config,system,output,call_model):
    lookup = {q["task_id"]:q for q in questions}
    for row in raw:
        graded = grade_result(lookup[row["task_id"]],row,config,system,call_model)
        append_jsonl(output,graded)
        print(f"[GRADE] {row['model_name']} {row['task_id']}: {graded['grading_status']}",flush=True)
