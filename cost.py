# USD per 1M tokens, standard paid tier, text input.
# Source: ai.google.dev/gemini-api/docs/pricing, checked 2026-12-08.
PRICES = {
    "gemini-3.5-flash":      {"input": 1.50, "output": 9.00},
    "gemini-3.7-flash":      {"input": 0.75, "output": 3.75},
    "gemini-3.1-flash-lite": {"input": 0.25, "output": 1.50},
    "gemini-3-flash-preview": {"input": 0.50, "output": 3.00},
    "gemini-2.5-flash":      {"input": 0.30, "output": 2.50},
    "gemini-2.5-flash-lite": {"input": 0.10, "output": 0.40},
    "gemini-3.6-flash":      {"input": 0.75, "output": 3.75},
}

def compute_cost(model, usage):
    if model not in PRICES:
        raise KeyError(f"No price for {model}. Add it to PRICES from the pricing page.")
    p = PRICES[model]
    input_tokens = (usage.prompt_token_count or 0) + (usage.tool_use_prompt_token_count or 0)
    output_tokens = (usage.total_token_count or 0) - input_tokens
    return (input_tokens * p["input"] + output_tokens * p["output"]) / 1_000_000