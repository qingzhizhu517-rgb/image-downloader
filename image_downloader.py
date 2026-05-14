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


ILLEGAL_CHARS = r'/\:*?"<>|'


def sanitize_filename(name):
    for c in ILLEGAL_CHARS:
        name = name.replace(c, "")
    return name


def generate_filenames(base_name, count):
    base = sanitize_filename(base_name)
    if "." not in base:
        base += ".jpg"
    if count <= 1:
        return [base]
    name, ext = base.rsplit(".", 1)
    return [f"{name}_{i}.{ext}" for i in range(1, count + 1)]


def parse_input_lines(text):
    lines = []
    for part in text.replace(",", "\n").splitlines():
        stripped = part.strip()
        if stripped:
            lines.append(stripped)
    return lines
