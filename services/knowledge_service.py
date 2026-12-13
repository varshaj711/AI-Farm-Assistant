
import json
from pathlib import Path

DATA_FILE = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "farming_knowledge.json"
)


def get_farming_advice(crop, problem):
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            knowledge = json.load(file)
    except (OSError, json.JSONDecodeError):
        return None

    problem = problem.lower()
    crop = crop.lower()

    keywords = {
        "yellow leaves": ["yellow", "yellowing"],
        "leaf spots": ["spot", "spots", "lesions"],
        "curling leaves": ["curl", "curling", "curled"]
    }

    for item in knowledge:
        if item["crop"] != crop:
            continue

        symptom = item["symptom"]
        symptom_keywords = keywords.get(symptom, [symptom])

        if any(word in problem for word in symptom_keywords):
            return item

    return None
