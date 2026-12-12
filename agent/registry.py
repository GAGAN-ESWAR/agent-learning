from pathlib import Path
import yaml

REGISTRY_FILE = Path(__file__).parent.parent / "models.yaml"


def load_registry():
    with open(REGISTRY_FILE, encoding="utf-8") as f:
        return yaml.safe_load(f)


REGISTRY = load_registry()
DEFAULT_MODEL = REGISTRY["default_model"]


def get_model_info(model):
    models = REGISTRY["models"]
    if model not in models:
        raise KeyError(f"Model '{model}' is not in models.yaml. Add it with its price.")
    return models[model]


def models_by_tier(tier):
    return [name for name, info in REGISTRY["models"].items() if info["tier"] == tier]