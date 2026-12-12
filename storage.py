import json
import os
from typing import Any, Dict

STATE_FILE = "players_state.json"


def _default_player(user_id: int, start_balance: int, max_ap: int) -> Dict[str, Any]:
    return {
        "user_id": user_id,
        "balance": start_balance,
        "ap": max_ap,
        "reputation": 0,
        "turn": 1,
        "inventory": [],
        "inspected": [],
        "checked": [],
        "sold_count": 0,
    }


def load_all_state() -> Dict[str, Any]:
    if not os.path.exists(STATE_FILE):
        return {}
    with open(STATE_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_all_state(data: Dict[str, Any]) -> None:
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def get_player(user_id: int, start_balance: int, max_ap: int) -> Dict[str, Any]:
    all_data = load_all_state()
    key = str(user_id)
    if key not in all_data:
        all_data[key] = _default_player(user_id, start_balance, max_ap)
        save_all_state(all_data)
    return all_data[key]


def save_player(player: Dict[str, Any]) -> None:
    all_data = load_all_state()
    all_data[str(player["user_id"])] = player
    save_all_state(all_data)
