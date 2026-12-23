# Humidifier 700 HVAC watchdog

Install the [Home Assistant heartbeat package](humidifier_700_heartbeat.yaml)
before installing the firmware. The controller deliberately refuses to
energize its relay when the heartbeat is missing, stale, or not reporting
heating and fan-on.

## Setup in Home Assistant

- If using Home Assistant packages, place `humidifier_700_heartbeat.yaml`
  in your configured packages directory. Use underscores, not hyphens, in the
  filename: `!include_dir_named` uses the filename as the package key. If you
  previously copied the hyphenated file, rename it rather than keeping both.
  Otherwise, merge its template list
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

## Operating status and runtime monitoring

No new Home Assistant helper is needed for the following device entities:

- **Operating Status**: explains the first active interlock or demand condition
  (seasonally disabled, waiting for fresh HVAC data, waiting for heat and
  blower, HVAC startup delay, invalid humidity or target, humidifying, demand
  waiting for the 10-second control cycle, or humidity target satisfied).
  Status updates about once per second; Humidifier Running remains the
  definitive indication of the commanded relay state.
- **Runtime Today**: cumulative commanded relay-on hours in the current local
  calendar day, refreshed every 15 seconds. The date comes from the existing
  Home Assistant time source (including time zone); when the clock is invalid,
  the daily sensor is unavailable until time is synchronized.
- **Lifetime Runtime**: cumulative commanded relay-on hours since installing
  this firmware, refreshed every 15 seconds and restored after reboot.

Counters start at zero on first installation. They sample the relay state
once per second using monotonic time, not wall-clock differences. At
midnight, the daily counter resets; the lifetime counter does not. Clock
corrections may shift daily attribution. The record is checkpointed every
five minutes; ESPHome's normal flash flush interval adds up to about a
minute, so an abrupt power loss may lose roughly six minutes of recent
runtime. The lifetime sensor uses the total state class rather than
total-increasing to avoid a small rollback being treated as a meter reset.
Both counters indicate commanded relay time, not confirmed fan, water flow,
or electrical current. Actual runtime before this firmware is not known.

Bench-check: with the load safely isolated, verify each status while changing
the master, HVAC conditions and humidity demand. Check that both counters
increase only with the relay ON, stop when OFF, survive a normal reboot,
and that the daily counter resets on the next local date while lifetime
runtime remains unchanged.

## Fireplace

See [Fireplace supervised control](fireplace.md) and the
[fireplace heartbeat helper](fireplace_heartbeat.yaml).
The repository firmware is intentionally inhibited pending hardware approval;
build/test only with an isolated dummy load, and do not deploy on the gas
appliance until the prerequisites are satisfied.
