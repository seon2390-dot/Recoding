"""Load and save the JSON configuration file used by the recorder app."""
import json
from pathlib import Path

DEFAULT_CONFIG = {
    "video_resolution": [1920, 1080],
    "preview_resolution": [800, 480],
    "bitrate": 10000000,
    "output_dir": "~/Videos/recording",
    "flip_horizontal": False,
    "flip_vertical": False,
}

CONFIG_PATH = Path(__file__).resolve().parent.parent / "config.json"


def load_config() -> dict:
    if CONFIG_PATH.exists():
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            user_config = json.load(f)
        config = {**DEFAULT_CONFIG, **user_config}
    else:
        config = dict(DEFAULT_CONFIG)
        save_config(config)
    config["output_dir"] = str(Path(config["output_dir"]).expanduser())
    return config


def save_config(config: dict) -> None:
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2, ensure_ascii=False)
