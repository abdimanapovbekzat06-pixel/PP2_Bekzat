import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

SETTINGS_FILE = BASE_DIR / "settings.json"
LEADERBOARD_FILE = BASE_DIR / "leaderboard.json"

DEFAULT_SETTINGS = {
    "sound": True,
    "car_color": "blue",
    "difficulty": "Normal"
}


def load_settings():
    if not SETTINGS_FILE.exists():
        return DEFAULT_SETTINGS.copy()

    with open(SETTINGS_FILE, "r") as file:
        return json.load(file)


def save_settings(settings):
    with open(SETTINGS_FILE, "w") as file:
        json.dump(settings, file, indent=4)


def load_leaderboard():
    if not LEADERBOARD_FILE.exists():
        return []

    with open(LEADERBOARD_FILE, "r") as file:
        return json.load(file)


def save_score(username, score, distance):
    leaderboard = load_leaderboard()

    leaderboard.append({
        "name": username,
        "score": score,
        "distance": int(distance)
    })

    leaderboard.sort(
        key=lambda player: player["score"],
        reverse=True
    )

    leaderboard = leaderboard[:10]

    with open(LEADERBOARD_FILE, "w") as file:
        json.dump(leaderboard, file, indent=4)