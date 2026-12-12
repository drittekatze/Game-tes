import json
import random
from typing import Any, Dict, Optional, Tuple


def load_config(path: str = "lots_data.json") -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def get_lot_by_id(config: Dict[str, Any], lot_id: str) -> Optional[Dict[str, Any]]:
    for lot in config["lots"]:
        if lot["id"] == lot_id:
            return lot
    return None


def format_lot_card(lot: Dict[str, Any], player: Dict[str, Any]) -> str:
    lot_id = lot["id"]
    lines = [
        f"*{lot['title']}*",
        f"Запрос продавца: *{lot['asking_price']} у.е.*",
        f"«{lot['seller_pitch']}»",
        f"Признаки: {lot['visible_clues']}",
    ]
    if lot_id in player["inspected"]:
        lines.append(f"🔎 Осмотр: {lot['inspect_info']}")
    if lot_id in player["checked"]:
        lines.append(f"📡 Пробив/рынок: {lot['check_info']}")
    return "\n".join(lines)


def inspect_lot(player: Dict[str, Any], lot: Dict[str, Any]) -> Tuple[bool, str]:
    if player["ap"] <= 0:
        return False, "Закончились очки действий на этот ход — завершай ход или бери как есть."
    lot_id = lot["id"]
    if lot_id in player["inspected"]:
        return False, "Этот лот ты уже осмотрел."
    player["ap"] -= 1
    player["inspected"].append(lot_id)
    return True, f"Осмотр выполнен (-1 ОД): {lot['inspect_info']}"


def check_lot_market(player: Dict[str, Any], lot: Dict[str, Any]) -> Tuple[bool, str]:
    if player["ap"] <= 0:
        return False, "Закончились очки действий на этот ход."
    lot_id = lot["id"]
    if lot_id in player["checked"]:
        return False, "Рынок и контекст по этому лоту уже пробиты."
    player["ap"] -= 1
    player["checked"].append(lot_id)
    return True, f"Пробив завершён (-1 ОД): {lot['check_info']}"


def buy_lot_with_haggle(
    player: Dict[str, Any], lot: Dict[str, Any], discount_pct: int = 10
) -> Tuple[bool, str]:
    haggle_roll = random.random()
    if discount_pct > 0 and haggle_roll < 0.25:
        return False, "Продавец психанул из-за торга и свернул сделку."

    final_price = max(1, round(lot["asking_price"] * (100 - discount_pct) / 100))
    if player["balance"] < final_price:
        return False, f"Не хватает средств: нужно {final_price} у.е., на руках {player['balance']} у.е."

    player["balance"] -= final_price
    extra_cost = 0
    note = ""
    if random.random() < lot["hidden_defect_risk"]:
        extra_cost = min(player["balance"], 15)
        player["balance"] -= extra_cost
        note = f" ⚠️ {lot['hidden_defect_note']}"

    item = {
        "lot_id": lot["id"],
        "title": lot["title"],
        "cost_total": final_price + extra_cost,
        "market_min": lot["market_min"],
        "market_max": lot["market_max"],
    }
    player["inventory"].append(item)
    msg = f"Взял за {final_price} у.е. (итого с расходами: {item['cost_total']} у.е.).{note}"
    return True, msg


def sell_first_item(player: Dict[str, Any]) -> Tuple[bool, str]:
    if not player["inventory"]:
        return False, "На руках сейчас пусто — брать нечего на сбыт."
    item: Dict[str, Any] = player["inventory"].pop(0)
    sale_price = random.randint(item["market_min"], item["market_max"])
    player["balance"] += sale_price
    player["sold_count"] += 1
    profit = sale_price - item["cost_total"]
    rep_delta = 1 if profit > 0 else (-1 if profit < 0 else 0)
    player["reputation"] += rep_delta
    sign = "+" if profit >= 0 else ""
    return (
        True,
        f"Слил «{item['title']}» за {sale_price} у.е. Профит: {sign}{profit} у.е. Репутация: {rep_delta:+d}.",
    )


def next_turn(player: Dict[str, Any], max_ap: int) -> str:
    player["turn"] += 1
    player["ap"] = max_ap
    player["inspected"] = []
    player["checked"] = []
    return f"Наступил ход №{player['turn']}. Очки действий восстановлены до {max_ap}."
  
