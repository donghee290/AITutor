import json
import os
from datetime import datetime
from typing import Any, Dict, List, Optional

# Pricing table (per 1,000,000 tokens)
PRICING: Dict[str, Dict[str, Dict[str, float]]] = {
    "gpt-5.4": {
        "default": {
            "input": 2.50 / 1_000_000,
            "cached_input": 0.25 / 1_000_000,
            "output": 15.00 / 1_000_000,
        },
        "flex": {
            "input": 1.25 / 1_000_000,
            "cached_input": 0.13 / 1_000_000,
            "output": 7.50 / 1_000_000,
        },
        "priority": {
            "input": 5.00 / 1_000_000,
            "cached_input": 0.50 / 1_000_000,
            "output": 30.00 / 1_000_000,
        },
    },
    "gpt-4o-mini": {
        "default": {
            "input": 0.15 / 1_000_000,
            "cached_input": 0.075 / 1_000_000,
            "output": 0.60 / 1_000_000,
        }
    }
}

LOG_FILE = os.path.join(os.path.dirname(__file__), "llm_usage_logs.jsonl")


def _get_val(obj: Any, key: str, default: int = 0) -> int:
    """Safe helper to get values from either dict or object."""
    if obj is None:
        return default
    if isinstance(obj, dict):
        val = obj.get(key, default)
    else:
        val = getattr(obj, key, default)
    return val if val is not None else default


def calc_cost_usd(model: str, service_tier: str, usage: Any) -> float:
    """Calculate estimated USD cost for a single LLM call."""
    pricing = PRICING.get(model, {}).get(service_tier)
    if not pricing:
        # Fallback to default tier if specific tier not found
        pricing = PRICING.get(model, {}).get("default")
    
    if not pricing:
        return 0.0

    prompt_tokens = _get_val(usage, "prompt_tokens", 0)
    completion_tokens = _get_val(usage, "completion_tokens", 0)
    
    # Extract cached tokens from prompt details (OpenAI V1 SDK or similar)
    p_details = (
        getattr(usage, "prompt_tokens_details", None) or 
        getattr(usage, "input_tokens_details", None)
    )
    if p_details is None and isinstance(usage, dict):
         p_details = usage.get("prompt_tokens_details") or usage.get("input_tokens_details")
    
    cached_tokens = _get_val(p_details, "cached_tokens", 0)
    # Some providers might use different keys like 'cached_input_tokens'
    if cached_tokens == 0:
        cached_tokens = _get_val(p_details, "cached_input_tokens", 0)
    non_cached = max(0, prompt_tokens - cached_tokens)
    
    # OpenAI bills reasoning tokens as part of completion_tokens.
    # No extra multiplication needed unless specified.
    return (
        non_cached * pricing["input"]
        + cached_tokens * pricing["cached_input"]
        + completion_tokens * pricing["output"]
    )


def generate_telemetry_markdown(telemetry_list: List[Any]) -> str:
    """
    여러 에이전트의 텔레메트리 기록을 합산하여 하나의 Markdown 보고서로 생성합니다.
    """
    if not telemetry_list:
        return ""

    total_prompt = 0
    total_cached = 0
    total_completion = 0
    total_reasoning = 0
    total_cost = 0.0
    max_latency = 0
    models = set()

    for rec in telemetry_list:
        total_prompt += _get_val(rec, "prompt_tokens", 0)
        total_cached += _get_val(rec, "cached_tokens", 0)
        total_completion += _get_val(rec, "completion_tokens", 0)
        total_reasoning += _get_val(rec, "reasoning_tokens", 0)
        total_cost += getattr(rec, "estimated_cost", 0.0)
        max_latency = max(max_latency, _get_val(rec, "latency_ms", 0))
        models.add(getattr(rec, "model", "unknown"))

    model_str = ", ".join(models)
    latency_sec = max_latency / 1000.0

    return (
        f"\n\n---\n"
        f"*Total Turn Usage ({model_str})*\n"
        f"*Input: {total_prompt:,} (incl. {total_cached:,} cached) | "
        f"Output: {total_completion:,} (incl. {total_reasoning:,} reasoning)*\n"
        f"*Max Latency: {latency_sec:.1f}s | Turn Cost: ${total_cost:.5f}*"
    )


def save_log(log: Dict[str, Any]) -> None:
    """Append a usage log entry to the JSON‑Lines file."""
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    if "createdAt" not in log:
        log["createdAt"] = datetime.utcnow().isoformat() + "Z"
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(log, ensure_ascii=False) + "\n")


def call_openai_with_cost_log(
    client: Any,
    session_id: str,
    turn_id: str,
    agent: str,
    model: str = "gpt-5.4",
    service_tier: str = "default",
    request: Dict[str, Any] = None,
    save_log_func: Any = save_log,
) -> Any:
    """Wrap OpenAI chat completion call, calculate cost, and persist a usage log."""
    if request is None:
        request = {}
    
    if "model" not in request:
        request["model"] = model

    start = datetime.utcnow()
    response = client.chat.completions.create(**request)
    
    usage = getattr(response, "usage", None)
    if not usage:
        return response

    # 1. Compute cost.
    estimated_cost = calc_cost_usd(model, service_tier, usage)
    
    # 2. Extract details accurately using the helper.
    prompt_tokens = _get_val(usage, "prompt_tokens", 0)
    completion_tokens = _get_val(usage, "completion_tokens", 0)
    
    p_details = (
        getattr(usage, "prompt_tokens_details", None) or 
        getattr(usage, "input_tokens_details", None)
    )
    cached_tokens = _get_val(p_details, "cached_tokens", 0)
    if cached_tokens == 0:
        cached_tokens = _get_val(p_details, "cached_input_tokens", 0)
    
    c_details = (
        getattr(usage, "completion_tokens_details", None) or
        getattr(usage, "output_tokens_details", None)
    )
    reasoning_tokens = _get_val(c_details, "reasoning_tokens", 0)

    log_entry = {
        "sessionId": session_id,
        "turnId": str(turn_id),
        "agent": agent,
        "model": model,
        "serviceTier": service_tier,
        "reasoningEffort": request.get("reasoning_effort", "none"),
        "inputTokens": prompt_tokens,
        "cachedInputTokens": cached_tokens,
        "outputTokens": completion_tokens,
        "reasoningTokens": reasoning_tokens,
        "estimatedCostUsd": estimated_cost,
        "latencyMs": int((datetime.utcnow() - start).total_seconds() * 1000),
        "requestId": getattr(response, "id", ""),
        "createdAt": datetime.utcnow().isoformat() + "Z",
    }
    
    if save_log_func:
        save_log_func(log_entry)
        
    # Inject properties into the response object for easier access.
    try:
        response.estimated_cost = estimated_cost
        response.latency_ms = log_entry["latencyMs"]
        response.cached_tokens = cached_tokens
        response.reasoning_tokens = reasoning_tokens
    except (AttributeError, TypeError):
        pass

    return response




