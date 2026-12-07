"""Ortak ayarları config.yaml dosyasından okuyan yardımcı."""

from pathlib import Path

import yaml

# src/config.py -> src -> proje kökü
PROJECT_ROOT = Path(__file__).resolve().parent.parent


def load_config(path: str | Path = "config.yaml") -> dict:
    """config.yaml'ı okur ve paths altındaki yolları proje köküne göre tam yola çevirir."""
    config_path = Path(path)
    if not config_path.is_absolute():
        config_path = PROJECT_ROOT / config_path
    with config_path.open(encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    # Notebook hangi klasörden çalışırsa çalışsın aynı dosyaları bulsun diye yollar tam yol olur.
    cfg["paths"] = {name: PROJECT_ROOT / rel for name, rel in cfg.get("paths", {}).items()}
    return cfg
