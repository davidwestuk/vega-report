import yaml
from pathlib import Path


def load_config():
    package_dir = Path(__file__).resolve().parent
    config_path = package_dir / "config.yaml"

    with open(config_path, "r") as f:
        return yaml.safe_load(f)
