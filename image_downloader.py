import json
import os

CONFIG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")


def load_api_key():
    if not os.path.exists(CONFIG_PATH):
        return ""
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data.get("api_key", "")


def save_api_key(key):
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump({"api_key": key}, f)
