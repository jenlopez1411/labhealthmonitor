"""Load and validate the YAML config."""
import yaml


def load_config(path: str = "config/config.yaml") -> dict:
    with open(path) as f:
        config = yaml.safe_load(f) or {}
    if not config.get("hosts"):
        raise ValueError("Config must define at least one host under 'hosts'")
    config.setdefault("thresholds", {})
    config.setdefault("alerts", {})
    return config
