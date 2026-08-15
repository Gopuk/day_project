import json
import os


def load_sample_timeline(name: str = "india_independence_sample.json"):
    path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", name)
    if not os.path.exists(path):
        return []
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)
