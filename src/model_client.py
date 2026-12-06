import json
import os
import time
from .dataset import ROOT

def load_configs():
    return json.loads((ROOT / "configs/models.json").read_text(encoding="utf-8"))

def check_keys(configs, names):
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env")
    for name in names:
        if name not in configs:
            raise ValueError(f"Unknown model: {name}")
        key = configs[name]["api_key_env"]
        if not os.getenv(key):
            raise ValueError(f"Missing environment variable: {key}")

def create_client(config):
    from openai import OpenAI
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env")
    return OpenAI(api_key=os.environ[config["api_key_env"]], base_url=config["base_url"], timeout=config.get("timeout", 120), max_retries=0)

def call_model(prompt, config, system_prompt):
    """One independent request; no answer key in target calls."""
    start = time.perf_counter()
    result = {"model":config["model"],"question":prompt,"answer":None,"finish_reason":None,"prompt_tokens":None,"completion_tokens":None,"total_tokens":None,"status":"error","error":None}
    try:
        with create_client(config) as client:
            response = client.chat.completions.create(model=config["model"], messages=[{"role":"system","content":system_prompt},{"role":"user","content":prompt}], **config["parameters"])
        choice = response.choices[0]
        result.update(model=response.model, answer=choice.message.content, finish_reason=choice.finish_reason, status="success")
        if response.usage:
            for key in ("prompt_tokens","completion_tokens","total_tokens"):
                result[key] = getattr(response.usage,key,None)
    except Exception as exc:
        # Never dump credentials or request headers into the result.
        result["error"] = type(exc).__name__
        if getattr(exc,"status_code",None):
            result["error"] += f" (HTTP {exc.status_code})"
    result["latency"] = round(time.perf_counter()-start, 4)
    return result
