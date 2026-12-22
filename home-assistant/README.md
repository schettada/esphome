# Humidifier 700 HVAC watchdog

Install the [Home Assistant heartbeat package](humidifier-700-heartbeat.yaml)
before installing the firmware. The controller deliberately refuses to
energize its relay when the heartbeat is missing, stale, or not reporting
heating and fan-on.

## Setup in Home Assistant

- If using Home Assistant packages, place `humidifier-700-heartbeat.yaml`
  in your configured packages directory. Otherwise, merge its template list
  into the existing `template:` section of `configuration.yaml` (do not
  duplicate the top-level key).
- Check the configuration and reload template entities or restart Home Assistant.
- Confirm `sensor.humidifier_700_hvac_heartbeat` exists in Developer Tools >
  States and changes at least every 15 seconds. If the entity ID differs,
  update the ESPHome `hvac_heartbeat_entity` substitution.
- Confirm `climate.main_floor` exposes actual HVAC action and blower feedback
  through `hvac_action` and `fan`. The previous firmware used these attributes.
  If `fan` is only a requested fan setting, do not treat it as proven airflow;
  use a confirmed blower/airflow signal or professionally installed interlock.
- Confirm the heartbeat reports `<epoch>|heating|on` only while both conditions
  are actually true, otherwise `<epoch>|blocked|off`. Keep the existing
  manufacturer-required physical controls and interlocks in place.
- Compile and install the ESPHome node. Its master switch and existing targets
  are unchanged. When enabled, allow the 30-second heating startup delay.

## Behavior

The ESP32 requires a state-subscribed API client, synchronized HA time, and a
heartbeat timestamp younger than 45 seconds (2 seconds of future clock skew
allowed). The heartbeat carries the HVAC action and fan status atomically,
and updates on HVAC changes and every 15 seconds. Only the heating + fan-on
packet permits humidification. The 120-second shutdown hold is removed:
a lost eligibility signal commands the relay OFF immediately when processed.
A one-second periodic guard also enforces the master switch, fresh heartbeat,
eligible HVAC, and valid humidity. The existing 10-second humidity demand
logic and 30-second startup delay remain.

The helper detects Home Assistant transport/update loss but does not prove
thermostat data or physical airflow is current if the upstream integration
itself silently freezes while reporting heating and fan-on.

## Bench-check before relying on it

With the humidifier safely isolated from water and its load, check:
master OFF; master ON with heat and fan; HVAC idle/cooling; blower lost;
Home Assistant disconnected; helper unavailable or stale; reconnect; reboot;
invalid humidity. Expect relay OFF except valid heating/fan with humidity
demand after the start delay. Confirm actual wiring and appliance safety
controls separately with qualified help as appropriate.
