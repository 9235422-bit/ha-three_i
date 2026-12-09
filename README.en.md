[Русский](README.md) | 🇬🇧 English

# 3i Robot Vacuum — integration for Home Assistant

Unofficial integration of **3i** robot vacuums (P10 Ultra and other models of the 3irobotix / Picea ecosystem) into Home Assistant: cleaning control, status, battery, base station, consumable life, water level, **room map**, per-room cleaning with names taken from the app, and **base station control** (dust collection, mop washing, hair cutting, drying).
Works through the official 3i cloud: HTTP authorization + MQTT (TLS, port 8883). There is no local access to the robot — an internet connection and a 3i Home account are required.

---

## ⚠️ Please read first

- This integration **is not a 3i / Picea product** and uses an unofficial cloud API. It may change or stop working at any time.
- Your 3i account password is stored in the Home Assistant integration settings (`.storage/core.config_entries`) — as with most other integrations. HA does not encrypt this file: it is visible in backups. Do not add the integration to an HA instance that third parties can access.
- One 3i account = one robot = one integration entry.

## Features (v0.3.0)

- **vacuum** — start / pause / stop / return to dock, suction power, `send_command` for direct cloud commands and `set_property` (any robot property, exactly as the app does it);
- **room map** — an `image` entity with a PNG map (transparent background, fits both light and dark themes), auto-refresh: on connect, every 15 minutes, and 90 s after the robot returns to the dock; an «Update map» button for a manual request;
- **room cleaning buttons** — created automatically from the map with names taken from the app («Clean: Kitchen»); if a manual `room_ids` list is set, it is used instead;
- **base station buttons** — «Collect dust», «Wash mops», «Cut hair», «Dry mops», «Stop drying». These are regular `button` entities, so they can be called from automations (e.g. drying at night on a cheap tariff);
- **human-readable station status** — «Washing mops», «Drying mops · 2 h 59 min left», «Collecting dust», «Cutting hair off the brush» instead of the vague «Station active»; the vacuum now exposes a `station_drying_left_min` attribute — how many minutes of drying are left;
- **sensors** — battery, station status, error code, cleaning area and time, Wi-Fi, life of 4 consumables, firmware version, map attributes (`rooms`, `map_name`, `floor_area_m2`, etc.);
- **select** for water level.

## Supported

| Model | Status |
| --- | --- |
| 3i P10 Ultra | tested by the authors (firmware P4.6.158_49, RU and CN accounts) |
| Other 3irobotix / Picea models | likely working, not tested |

## Installation

### Manually

1. Download the latest release, unpack the `three_i` folder into `<config>/custom_components/three_i`.
2. Restart Home Assistant.
3. Settings → Devices → **Add integration** → «3i Robot Vacuum».

### Via HACS

1. HACS → Integrations → ⋮ → Custom repositories.
2. Type: `Integration`, Repository: `https://github.com/suxobludov/ha-three_i`, add.
3. Find «3i Robot Vacuum» → Install → restart HA.

## Configuration

When adding, three fields are requested:

| Field | Where to get it |
| --- | --- |
| Login | email or phone of the 3i Home account |
| Password | password of that account |
| Serial number | sticker on the bottom of the robot, format like `P10UJPxxxxxxxxx`; also shown in the 3i Home app under device details |

Login and password are validated by a real cloud sign-in: if the cloud rejects the credentials, the integration will not be created and will show an error.
The serial number is exactly the MQTT `device_id` in the topics, which is why it is required.

### Shared access (second account)

> **Second (shared) account:** if Home Assistant logs in with an account that the robot was shared to from the main app, open the official 3i Home app with this second account once and **accept the invitation** (it is shown on first login). Until the invitation is accepted, the cloud gives such an account read-only access: the map, statuses and telemetry work, but control commands are silently dropped — buttons in HA will press «successfully», but the robot will not react.

### Rooms

Room buttons are created **automatically from the map** — with room names taken from the app. Nothing needs to be entered.
The manual list remains as an override: Settings → Devices → 3i → Configure → «Room IDs». If the field is filled, buttons are built from it (room numbers usually go sequentially from 10: the first is 10, the second is 11, etc.; a shift is possible after splitting/merging rooms in the app). Empty field + unavailable map = no room buttons, everything else still works.

### `send_command` examples

```
# Clean specific rooms
service: vacuum.send_command
data:
  entity_id: vacuum.3i_p10_ultra
  command: clean_rooms
  params:
    room_ids: [10, 16]

# Any robot property (as in the app): section, water, repeat_state...
service: vacuum.send_command
data:
  entity_id: vacuum.3i_p10_ultra
  command: set_property
  params:
    section: 1

# Water level: 1 low, 2 medium, 3 high
service: vacuum.send_command
data:
  entity_id: vacuum.3i_p10_ultra
  command: set_water_level
  params:
    water: 2

# Base station action: station_act = 1 wash, 2 dry, 3 dust collection, 4 hair cutting
# ctrl_value = 1 start, 0 stop (to stop drying)
service: vacuum.send_command
data:
  entity_id: vacuum.3i_p10_ultra
  command: start_station_act
  params:
    station_act: 2
    ctrl_value: 1

# Any 3i cloud service directly
service: vacuum.send_command
data:
  entity_id: vacuum.3i_p10_ultra
  command: start_recharge
```

Ready-made scenario examples are in `docs/`: «room cleaning with mode, power, water and passes» (`3i-map-research/`) and a tablet dashboard example (`dashboard-example/`).

## Consumable life

The robot reports **hours used**, percentages are calculated from the full life: main brush 360 h, side brush 180 h, HEPA 180 h, mops 300 h. The values are set in `const.py` (`CONSUMABLE_MAX_HOURS`) — if your model has a different life, edit it there.

## Troubleshooting

The log is found by the `3i` prefix. Common symptoms:

| Symptom | Cause |
| --- | --- |
| «3i cloud rejected the login» | credentials from another app (ILIFE etc.) or region is not `cn` |
| Robot `unavailable` after a restart | cloud is unavailable, HA will retry the connection on its own |
| Sensors are empty | the robot sends only changes; a full poll runs on connect and every 5 minutes |
| Wrong MQTT topic | incorrect serial number |
| Map does not appear | the robot has not uploaded a map recently; press «Update map», check the `map_file_note` attribute |
| Commands do not go through although login and telemetry work | shared account: the invitation has not been accepted in the official app — see «Shared access» above |

## Limitations

- The robot camera is not supported (video goes through Agora RTC, a separate authorization chain).
- Region: tested on the Chinese cluster (`cn-appaiot.3irobotix.net`), including accounts from Russia. Other regions may require host discovery (`network-service/domains/list`).
- Multi-room maps: per-contour coloring is tested on a real home with 5 rooms; reports about unusual floor plans are welcome.
- The robot's live position on the map in real time is not shown (the robot sends coordinates separately, support is planned).
- Station settings (auto-drying, drying duration, auto dust collection, hot water, detergent) are not yet available from HA — the robot reports them, but the way to change them through the cloud has not been researched yet.

## Credits

- **Sasha (@9235422-bit)** — room map, automatic room buttons, `set_property` (v0.2.0); base station control and human-readable station status (v0.3.0);
- **lafriks/python-karcher** (MIT) — map protobuf schema and the method for decoding map files (Kärcher robots run on the same 3irobotix cloud);
- **maximedeprince** — `aiot_probe.py` and the protocol breakdown in ha-ilife#37.

## License

MIT. 3i trademarks belong to Picea / 3i Technology. Part of the map-parsing logic is based on lafriks/python-karcher (MIT).
