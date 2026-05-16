from __future__ import annotations

SESSION_HOUR_MAP: dict[int, str] = {
    0: "London", 1: "London", 2: "London", 3: "London", 4: "London", 5: "London",
    6: "NyPre", 7: "NyOpen", 8: "NyOpen", 9: "NyMid", 10: "NyMid", 11: "NyMid", 12: "NyMid",
    13: "PowerHr", 18: "Asia", 19: "Asia", 20: "Asia", 21: "Asia", 22: "Asia", 23: "Asia",
}

def session_label_from_hour(hour: int) -> str:
    return SESSION_HOUR_MAP.get(int(hour), "other")

SESSION_LABEL_ORDER: list[str] = ["London", "NyPre", "NyOpen", "NyMid", "PowerHr", "Asia", "other"]
