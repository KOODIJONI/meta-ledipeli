
SCORE_PATH="/data/highscore.json"
import os 
import json

def save_high_score(game_name: str, score: int):
    if not isinstance(game_name, str) or not game_name:
        return 0

    if not isinstance(score, int) or score < 0:
        return 0

    os.makedirs(os.path.dirname(SCORE_PATH), exist_ok=True)

    try:
        with open(SCORE_PATH, "r") as f:
            data = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        data = {}

    if not isinstance(data, dict):
        data = {}

    previous = data.get(game_name, 0)
    data[game_name] = max(previous, score)

    try:
        with open(SCORE_PATH, "w") as f:
            json.dump(data, f)
    except Exception as e:
        print(f"Error saving high score: {e}")
        return previous

    return data[game_name]

def get_high_score(game_name: str) -> int:

    if game_name is None:
        return 0
    try:
        with open(SCORE_PATH, "r") as f:
            data = json.load(f)
            return data.get(game_name, 0)
    except Exception as e:
        print(f"Error reading high score: {e}")
        return 0