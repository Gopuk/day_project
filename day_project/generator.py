import json
from datetime import datetime
from typing import List, Dict, Optional


def generate_synthetic_timeline(topic: str, start_year: int, end_year: int) -> List[Dict]:
    """Generate a deterministic synthetic timeline between start_year and end_year.

    This is a safe fallback that does not call any external model. Use it to bootstrap data.
    """
    events = []
    span = max(1, end_year - start_year)
    # create up to 8 synthetic events evenly spaced
    num_events = min(8, span)
    for i in range(num_events):
        year = start_year + int(i * span / max(1, num_events - 1))
        events.append({
            "id": i + 1,
            "year": year,
            "title": f"{topic} — event {i+1} ({year})",
            "description": f"Synthetic placeholder event for {topic} in {year}.",
        })
    return events


def example_india_independence():
    data = [
        {"year": 1857, "title": "First War of Independence", "description": "Also called the Sepoy Mutiny; early rebellion against British rule."},
        {"year": 1885, "title": "Formation of Indian National Congress", "description": "Political organisation aimed at greater Indian participation in governance."},
        {"year": 1919, "title": "Jallianwala Bagh Massacre", "description": "A massacre that galvanized the independence movement."},
        {"year": 1930, "title": "Salt March", "description": "Gandhi's nonviolent protest against the salt tax."},
        {"year": 1942, "title": "Quit India Movement", "description": "Mass protest demanding an end to British rule."},
        {"year": 1947, "title": "Independence and Partition", "description": "India gains independence on August 15, 1947; partition creates Pakistan."},
    ]
    return data


def save_timeline(path: str, timeline: List[Dict]):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(timeline, f, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    timeline = example_india_independence()
    save_timeline("./data/india_independence.json", timeline)
    print("Saved example timeline to ./data/india_independence.json")
