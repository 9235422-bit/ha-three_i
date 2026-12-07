"""Автор интеграции 3i Robot Vacuum (ha-three_i) — suxobludov. Этот модуль — дополнение к ней.

Базовая станция: действия и понятный статус.

Коды сняты с приложения 3i (запись MQTT, P10 Ultra, прошивка P4.6.158_49):
  service.start_station_act {"station_act": N, "ctrl_value": 1}  — запустить
  service.start_station_act {"station_act": 2, "ctrl_value": 0}  — остановить сушку
  N: 1 — промывка салфеток (после неё робот сам включает сушку),
     2 — сушка салфеток, 3 — сбор пыли, 4 — срезка волос со щётки.
Пока действие идёт, робот присылает свойство station_act:
  1 — промывка, 2 — сушка, 4 — срезка волос, 5 — сбор пыли (вместе с dust_action 1).
Во время сушки work_time = {"type": 3, "total": 10800, "surplus": <осталось, с>}.
"""

from __future__ import annotations

from .const import STATUS_TEXT

# ключ: (station_act для команды, имя кнопки, значок)
STATION_ACTIONS: dict[str, tuple[int, str, str]] = {
    "dust": (3, "Собрать пыль", "mdi:delete-empty"),
    "wash": (1, "Промыть салфетки", "mdi:water-sync"),
    "hair": (4, "Срезать волосы", "mdi:content-cut"),
    "dry": (2, "Сушка салфеток", "mdi:weather-windy"),
}

# что делает станция по свойству station_act
STATION_ACT_TEXT: dict[int, str] = {
    1: "Промывка салфеток",
    2: "Сушка салфеток",
    4: "Срезка волос со щётки",
    5: "Сбор пыли",
}


def drying_left_min(attrs: dict) -> int | None:
    """Сколько минут осталось сушить (если сушка идёт)."""
    work = attrs.get("work_time")
    if attrs.get("station_act") == 2 and isinstance(work, dict) and work.get("type") == 3:
        try:
            return max(0, int(work.get("surplus", 0)) // 60)
        except (TypeError, ValueError):
            return None
    return None


def station_status_text(attrs: dict) -> str | None:
    """Текст статуса станции по свойствам робота."""
    act = attrs.get("station_act")
    if act in STATION_ACT_TEXT:
        text = STATION_ACT_TEXT[act]
        left = drying_left_min(attrs)
        if left:
            text += f" · ещё {left // 60} ч {left % 60:02d} мин" if left >= 60 else f" · ещё {left} мин"
        return text
    if attrs.get("dust_action") == 1:
        return "Сбор пыли"
    if attrs.get("back_to_wash") == 1:
        return "Промывка салфеток"
    if attrs.get("charge_state") == 1:
        return "На базе, зарядка"
    status = attrs.get("status")
    if status is not None:
        return STATUS_TEXT.get(status, f"Код {status}")
    return None
