**Автор интеграции 3i Robot Vacuum (ha-three_i) — suxobludov.** Эти материалы — дополнение к его интеграции.

# Базовая станция 3i P10 Ultra — коды из приложения

Снято 07.12.2026 записью MQTT, пока в приложении 3i нажимали функции станции по очереди
(P10 Ultra, прошивка P4.6.158_49, аккаунт из РФ, кластер cn). Лог —
`mqtt-4-station-app.log`, личные данные замазаны.

| Действие в приложении | Команда | Что робот сообщает, пока действие идёт |
|---|---|---|
| Сбор пыли | `service.start_station_act {"station_act": 3, "ctrl_value": 1}` | `station_act 5` + `dust_action 1`, ~20 с |
| Промывка салфеток | `{"station_act": 1, "ctrl_value": 1}` | `station_act 1`, `status 9`, ~3 мин, затем сам переходит в сушку (`station_act 2`) |
| Срезка волос со щётки | `{"station_act": 4, "ctrl_value": 1}` | `station_act 4`, ~2 мин |
| Сушка салфеток | `{"station_act": 2, "ctrl_value": 1}` | `station_act 2`, `status 10`, `work_time {"type": 3, "total": 10800, "surplus": <с>}` |
| Остановить сушку | `{"station_act": 2, "ctrl_value": 0}` | `station_act 0`, `status 4` |

Новая команда станции прерывает текущую: например, сбор пыли во время сушки сначала
останавливает сушку.

Настройки станции (автосушка `auto_airdry_switch`, длительность `airdry_frequency`,
автосбор `dust_auto_state`, горячая вода `hot_water_switch`, моющее средство `detergent`)
в эту запись не попали — их не переключали.
