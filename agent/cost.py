from agent.registry import get_model_info

def compute_cost(model, usage):
    info = get_model_info(model)
    input_tokens = (usage.prompt_token_count or 0) + (usage.tool_use_prompt_token_count or 0)
    output_tokens = (usage.total_token_count or 0) - input_tokens
    return (
        input_tokens * info["input_per_mtok"] + output_tokens * info["output_per_mtok"]
    ) / 1_000_000