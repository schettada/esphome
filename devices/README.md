# Device register and improvement backlog

Last baseline review: 2026-12-22 — source commit [53a8615](https://github.com/schettada/esphome/commit/53a86159709a44694c75d66d127833b84f47f4a7).
Latest verified baseline: [ESPHome 2026.12.2 CI, all six devices passed](https://github.com/schettada/esphome/actions/runs/51230053419) at [5c49cd9](https://github.com/schettada/esphome/commit/5c49cd991a3786cb720c32bb73b15a0fa1542c30).
CI verifies configuration and firmware compilation, not installation or physical operation. Installed firmware and hardware status are not independently verified.

## Quick index

| Device | Entrypoint | Open items |
|---|---|---|
| [Humidifier 700](#humidifier-700) | [humidifier-700.yaml](../humidifier-700.yaml) | HUM-01–HUM-06 |
| [Garage AIO](#garage-aio) | [aio.yaml](../aio.yaml) | AIO-01–AIO-03 |
| [Aquasure Water Softener](#aquasure-water-softener) | [aquasure.yaml](../aquasure.yaml) | AQU-05–AQU-08 |
| [Fireplace](#fireplace) | [fireplace.yaml](../fireplace.yaml) | FIR-03 (all physical/HA verification pending) |
| [Utility Meter](#utility-meter) | [utility-meter.yaml](../utility-meter.yaml) | RF-01–RF-04, UTM-01 |
| [Utility Meter S3 Zero](#utility-meter-s3-zero) | [utility-meter-s3-zero.yaml](../utility-meter-s3-zero.yaml) | RF-01–RF-04, S3Z-01 |
| [Shared packages / CI](#shared-packages-and-ci) | [common.yaml](../common.yaml) | SYS-01–SYS-02 |

## How to use this register

- **Implemented** means present in repository code. Do not recommend it again as a new feature.
- **Open – proposed** is an improvement candidate, not user approval to implement it.
- **Open – verify** is a known question or limitation needing evidence, an on-device check, or a decision.
- **In progress** means the user approved the item and implementation is underway.
- **Done** means implemented and verified at the stated level. Keep the item ID, evidence/commit, and remaining hardware limitations.
- Before changing a device, read its section and current source. Update this register alongside any functional change. Add new entrypoints when created, consolidate shared-package items, and preserve completed items rather than deleting history.
- A green CI run does not establish that firmware is installed on a device. Do not deploy or enable automatic OTA.

## Humidifier 700

Sources: [device](../humidifier-700.yaml), [humidifier package](../humidifier.yaml), [Home Assistant setup](../home-assistant/README.md). ESP32-S3; SHT4x; inverted relay; HA weather and HVAC inputs. Node name: `humidifier`; friendly name and device ID remain unchanged. The humidifier-specific GitHub package explicitly tracks `main` with `refresh: always`; CI resolves it locally. If migrating a node previously named `humidifier-700`, verify its new hostname/API connection in Home Assistant after a manual install.

### Implemented capabilities

- Seasonal **Central Humidifier** master switch (restores previous state, defaults OFF); internal physical relay, always OFF at boot.
- Auto/Manual selection, manual target slider (15–40%), and Set Auto button. **Already exists**; persistence is the separate HUM-02 item.
- Automatic outdoor-temperature target reset using weather.parker_nowcast, in °F: >=30 → 40%, >=20 → 35%, >=10 → 30%, >=0 → 25%, >=−10 → 20%, otherwise 15%. The computed Auto Target returns 30% when outdoor temperature is NaN; periodic target synchronization requires valid outdoor temperature.
- Indoor humidity and temperature, outdoor temperature/humidity, HVAC action and fan diagnostics.
- HVAC heartbeat every 15s, timeout 45s, 30s start delay, no shutdown hold; requires reported heating and blower-on, fails closed if missing/stale, master off or invalid humidity/target. Existing ±1% RH hysteresis and 10s demand control.
- Humidifier Running, HVAC Eligible, HVAC Data Fresh and Operating Status entities.
- Runtime Today (local day), Lifetime Runtime (checkpointed), both read-only and based on commanded relay state. Abrupt power loss may lose roughly six minutes.

### Completed work

| Item | Implementation/evidence |
|---|---|
| HUM-D01 Seasonal master switch, internal relay, running indicator | [939aa12](https://github.com/schettada/esphome/commit/939aa12a63479a73927c2678750a39f06d3c5789), CI passed |
| HUM-D02 HVAC heartbeat and shutdown interlock | [b312106](https://github.com/schettada/esphome/commit/b3121063b2bfb4d45add43745cea9ffcdf92a4f5), CI and mocked logic passed |
| HUM-D03 Operating status and daily/lifetime runtime | [53a8615](https://github.com/schettada/esphome/commit/53a86159709a44694c75d66d127833b84f47f4a7), CI and mocked logic passed |

### Backlog

| ID | Priority | Status | Improvement/acceptance criteria |
|---|---|---|---|
| HUM-01 | High | Open – proposed | Water panel maintenance: runtime since replacement, configurable reminder, maintenance due, reset button and last replacement date. Preserve lifetime counter. |
| HUM-02 | Medium | Open – proposed | Persist selected Auto/Manual mode and manual target across restart. Current Mode initially Auto and Target initially 35%; neither has restore_value enabled. Preserve automatic target recalculation and decide whether to keep a separate remembered manual target. |
| HUM-03 | Medium | Open – proposed | Configurable humidity hysteresis; existing ±1% already works. Retain safe defaults. |
| HUM-04 | Medium | Open – proposed | Configurable outdoor reset thresholds/targets rather than the existing fixed table. Do not reimplement outdoor-temperature adjustment. |
| HUM-05 | Optional | Open – proposed | Indoor RH sensor calibration/offset, with a reference measurement. |
| HUM-06 | High | Open – verify | Install and verify HA heartbeat helper ([underscore filename](../home-assistant/humidifier_700_heartbeat.yaml)) before flashing; confirm fan attribute is actual blower feedback, not a request. Bench-check interlocks, runtime persistence and midnight rollover. Heartbeat cannot detect a silently frozen upstream HVAC integration or prove physical airflow. |

## Garage AIO

Sources: [aio.yaml](../aio.yaml), [ld2410](../ld2410.yaml), [bme280](../bme280.yaml), [bh1750](../bh1750.yaml), [lights](../lights.yaml). ESP32-S3 DevKitM.

### Implemented capabilities

- LD2410C presence, moving/still targets, distances, energies, light and individual gate measurements.
- Radar configuration entities: timeout, light threshold, maximum gates, per-gate thresholds, engineering mode, Bluetooth, resolution, baud rate and output settings; restart, factory reset, query and firmware information.
- BME280 temperature, humidity, pressure and dew point; BH1750 illuminance; separate I²C buses.
- WS2812 status light; reset reason, free heap and loop time diagnostics.
- BLE proxy is commented out (not active).

### Backlog

| ID | Priority | Status | Improvement/acceptance criteria |
|---|---|---|---|
| AIO-01 | Medium | Open – verify | Check actual presence performance and gate thresholds in garage, rather than adding a duplicate presence feature. |
| AIO-02 | Optional | Open – proposed | Tune reporting/diagnostic entity exposure if HA history or entity noise is excessive; retain necessary radar configuration. |
| AIO-03 | Optional | Open – proposed | Decide whether BLE proxy is needed; currently disabled. Verify resource use and radar/Wi-Fi behavior before enabling. |

## Aquasure Water Softener

Sources: [aquasure.yaml](../aquasure.yaml), [water-softener.yaml](../water-softener.yaml), [lights](../lights.yaml), [ble-proxy](../ble-proxy.yaml). ESP32-S3 DevKitC; HC-SR04 (GPIO13 trigger, GPIO14 echo). User confirmed measured calibration endpoints of 19 cm full / 60 cm empty, and approved retaining the 5-minute sampling interval.

### Implemented capabilities

- Boot reading after 5 seconds; ultrasonic sample every 5 minutes; median of up to 3 attempts with publication every sample. Raw Measured Distance diagnostic in cm; 1.2 m echo timeout, reject nonfinite and out-of-geometry distances outside 2–100 cm.
- Existing Level name and YAML ID retained; level is a calibrated salt-height estimate, not weight or resin capacity. Persistent Home Assistant Full Distance and Empty Distance numbers displayed in inches (7.48 / 23.62 in defaults); minimum 5 cm (~1.97 in) calibration span. Invalid settings make the level unknown until corrected. Configuration values and measurement logic remain in centimeters internally. The original number names and ESPHome preference keys are unchanged; pre-existing cm values load unchanged, and inch input is converted back to cm before persisting. Measured Distance diagnostic remains in cm.
- Persistent Low Salt Threshold (15% default, 5–35% selectable); separate Low Salt binary problem sensor enters below threshold, clears at threshold + 5 percentage points. Hysteresis latch is runtime-only; first valid measurement re-evaluates after reboot.
- Measurement Valid, Salt Level Status and Last Valid Reading Age; invalid echo or calibration reports unknown level/low-salt state, never a false zero. A 15-minute last-valid timeout reports stale. No HA connection or clock is required for measurement logic.
- Status LED centrally evaluated on boot, each published reading, calibration/threshold changes and stale transition. Green at >=75%, yellow at >=40%, orange below 40%, red when low-salt alert is latched, blue while waiting/invalid/stale. Manual light changes are overwritten on the next evaluation.
- Measure Now button triggers an on-demand measurement for calibration. Active BLE proxy retained. Optional VL53L0X package remains disabled; sensor_height is retained only for that alternative.
- The device-specific `water_softener` remote package follows `main` with `refresh: always`; ESPHome refreshes it when processing the configuration, not on the running microcontroller. Firmware installation remains manual.
- Connectivity recovery: normal Wi-Fi scan (fast_connect disabled on this device), existing 15-minute Wi-Fi recovery timeout and fallback AP, 30-minute native API reboot watchdog (can restart periodically during a prolonged HA outage), reset reason and Wi-Fi signal diagnostics. No changes to shared packages or automatic OTA.

### Completed work

Repository implementation [f2f8cfa](https://github.com/schettada/esphome/commit/f2f8cfa400dcbe5dbffd3a3eba6c9fb95e458d7f); [ESPHome 2026.12.2 CI](https://github.com/schettada/esphome/actions/runs/51176577556) passed configuration and firmware compilation for Aquasure and all five other devices. No firmware deployment or physical verification has been performed.

| ID | Status | Implementation/evidence and remaining verification |
|---|---|---|
| AQU-01 | Done – repo/CI | Persistent HA Full Distance / Empty Distance calibration, measured endpoints confirmed by user, raw distance and invalid-pair protection; mocked calculation passed. Inch-display refinement [9835078](https://github.com/schettada/esphome/commit/9835078a6a5c08816f3924cd57ea3c1ddfa81583) with same cm preference keys; host-side conversion/restore/re-save checks and [all six device CI builds](https://github.com/schettada/esphome/actions/runs/51210206286) passed. Verify calibration values and unchanged level after manual update, then edit in inches and reboot to verify persistence. |
| AQU-02 | Done – repo/CI | Configurable Low Salt Threshold, low-salt binary alert and 5-point hysteresis; mocked threshold/hysteresis passed. Verify alert transitions in HA. |
| AQU-03 | Done – repo/CI | Five-minute publication, invalid/stale handling, gap-free LED evaluation, 1.2 m echo timeout and geometry check; mocked boot, raw-distance, invalid, stale and recovery cases passed. Verify actual echo reliability and LED behavior. |
| AQU-04 | Done – repo/CI | Measure Now button for calibration; compile passed. Verify physical measurement and HA update. |

### Backlog

| ID | Priority | Status | Improvement/acceptance criteria |
|---|---|---|---|
| AQU-05 | Optional | Open – proposed | Refill detection and last refill date; establish a reliable sustained rise threshold with real history before implementing. |
| AQU-06 | Optional | Open – proposed | Salt usage trend and estimated refill date; defer until calibration and refill detection are reliable. Prefer HA analytics initially. |
| AQU-07 | High | Open – verify | User reports cold-start unavailability following power outages, recovered by manual power cycle. Connectivity mitigation implemented and CI passed at [f2f8cfa](https://github.com/schettada/esphome/commit/f2f8cfa400dcbe5dbffd3a3eba6c9fb95e458d7f). Test device-only cold boot, simultaneous loss of device/router/HA power, delayed router/HA restoration and API watchdog. Record reset reason, LED status, router DHCP lease and IP reachability before power cycling. Confirm stable 5 V supply/cable and HC-SR04 echo voltage conversion to safe ESP32 input; if no LED or serial boot output, investigate EN/reset timing, brownout or genuinely stalled hardware (software watchdog cannot fix a non-booting MCU). Keep BLE proxy unless isolation tests implicate it. See [Espressif power-up/reset guidance](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html) and [HC-SR04 signal levels](https://learn.adafruit.com/ultrasonic-sonar-distance-sensors/pinouts). |
| AQU-08 | Optional | Open – proposed | Retain HC-SR04 initially; evaluate a moisture-resistant [A02YYUW UART / IP67 sensor](https://wiki.dfrobot.com/sen0311) only if invalid echoes or corrosion persist. Its 3 cm blind zone fits measured 19–60 cm, but its 60° sensing angle may detect tank walls. Bench-test mounting geometry and UART/logic compatibility before replacing the sensor. [ESPHome component](https://esphome.io/components/sensor/a02yyuw/). No sensor change approved. |

Validation: [host-side logic checks](../development/test_aquasure_logic.py) run with Python/PyYAML and C++17, passing raw distance validation, calibration, boot, threshold gaps, hysteresis, invalid readings, stale timeout and recovery; expanded with mocked legacy-cm preference restoration, inch display, inch-to-cm save and reboot tests. These checks mock entities and time; ESPHome CI has separately passed compilation, but actual persistence/network/hardware tests remain pending. After changing HA calibration, allow the normal ESPHome preferences write interval before abrupt power removal. Firmware is not deployed.

## Fireplace

Sources: [fireplace.yaml](../fireplace.yaml), [fireplace-package.yaml](../fireplace-package.yaml),
[HA setup/bench checklist](../home-assistant/fireplace.md), [HA heartbeat package](../home-assistant/fireplace_heartbeat.yaml).
ESP8266 ESP-01 1 MB; Acxico 5 V ESP-01 relay (user-provided ASIN B08PB6Q2JF).
User reports a gas fireplace on the original wall-switch circuit, physical
wall switch disconnected, HA-only electronic control, and independent manual
gas shutoff. The [HHT owner manual](https://downloads.hearthnhome.com/installmanuals/2496_981-DV3732BDV4236B-owner.pdf)
covers DV3732-B / DV3732L-B / DV4236-B with IntelliFire IPI; exact variant,
manufacturer approval of third-party relay, physical wiring and reset behaviour
remain unverified. Retain manufacturer safety controls. The gas isolation is
not an independent normal ON/OFF control.

### Implemented in the repository (not deployed)

- Existing Fireplace public switch name and ID retained; internal GPIO0 output
  retains existing polarity and ALWAYS_OFF restore mode. The firmware explicitly
  blocks ON requests with `installation_verified: "false"` pending separate
  qualified hardware approval. This software inhibit cannot guarantee the
  pre-initialization GPIO or the physical contacts are OFF.
- Single bounded local session with 15/30/45/60-minute duration, defaults to 30
  on reboot. OFF cancels the session; repeated ON and duration changes while
  active do not extend it. Timeout relocks, no automatic restart, no delayed
  action from an earlier session.
- HA heartbeat from a dedicated 15-second timestamp sensor, monotonic
  and synchronized clock age below 45 seconds, at most 2 seconds future
  skew, Wi-Fi and state-subscribed API connectivity required. Expiry, malformed
  or stale data and loss of health request OFF and relock; recovery never
  unlocks or resumes operation. One-second local guard; detected disconnect
  evaluated immediately. Control Lock defaults locked, locking requests OFF,
  and unlocking alone cannot start. All logic is software-only and the
  heartbeat does not prove physical appliance or flame state.
- Current/remaining session minutes, Operating Status, Last Shutdown Reason
  (session stop since reboot), HA Connection Healthy, daily and lifetime hours
  of commanded relay state, Wi-Fi Signal, Free Heap and Reset Reason. Runtime
  checkpointed every five minutes (normal flush can add about a minute;
  abrupt power loss may lose recent runtime). Daily date is America/Denver.
- Fireplace-specific removal of web server, captive portal and fallback AP;
  shared packages unchanged. Require native OTA encryption using the existing
  API key; no plaintext migration exception. OTA start/reboot requests OFF and
  maintenance inhibit. Serial recovery may be necessary. Manual, supervised
  operation only; no automatic activation, OTA or firmware deployment.

### Completed software work and remaining verification

| ID | Priority | Status | Improvement/acceptance criteria |
|---|---|---|---|
| FIR-01 | High | Done – repo/CI | Single session guard and cancelled manual OFF/ON cycles; host logic checks passed. Validate actual timeout and boot with disconnected dummy load. |
| FIR-02 | Medium | Done – repo/CI | Bounded selectable duration, current/remaining minutes; no bypass or extension. Check HA entity presentation. |
| FIR-03 | High | Open – verify (deployment blocker) | Qualified installer/dealer to verify approved wall-control interface, exact appliance variant, independent accessible manual OFF, original IPI safety controls, relay contact suitability/polarity/GPIO0 boot and power-outage behaviour. Do not deploy or enable installation gate until physical verification is separately approved. |
| FIR-04 | High | Done – repo/CI | Dedicated HA heartbeat + local watchdog + re-lock, no resume. Install helper and check actual HA connection/reconnection on an isolated load. |
| FIR-05 | High | Done – repo/CI | Device-specific web/captive portal/AP removal, encrypted native OTA only, maintenance lock. Verify resolved schema and actual secure recovery/serial path before installation. |
| FIR-06 | Medium | Done – repo/CI | Status and last shutdown reason (volatile); check display and shutdown transitions. |
| FIR-07 | Medium | Done – repo/CI | Wi-Fi Signal, Free Heap, Reset Reason; inspect runtime memory and recovery. |
| FIR-08 | Medium | Done – repo/CI | Software Control Lock defaults locked, locks after faults or timeout, unlock never starts. Not a physical or child-safety control. |
| FIR-09 | Optional | Done – repo/CI | Daily/lifetime commanded-runtime counters, flash checkpoint; test power interruption, midnight, reboot. Not physical flame feedback. |

Validation: [mocked C++ logic checks](../development/test_fireplace_logic.py)
passed locally for installation inhibit, boot, lock, duration, repeated ON,
manual cycles, timer expiry, loss/replay/invalid heartbeat and invalid clock,
network reconnect, maintenance, runtime checkpoint/restore, midnight and
millis rollover. Staging regression tests passed. ESPHome 2026.12.2 CI
configuration validation passed in [first run](https://github.com/schettada/esphome/actions/runs/51229671783); compile failed on ESPHome's bare entity ID pointer semantics in two publish helpers. Corrected the helpers and host mocks in [5c49cd9](https://github.com/schettada/esphome/commit/5c49cd991a3786cb720c32bb73b15a0fa1542c30). [Corrected CI run](https://github.com/schettada/esphome/actions/runs/51230053419) passed configuration and firmware compilation for all six devices. Fireplace compiled with the installation gate false (RAM 30,796/81,920 bytes, 37.6%; flash 400,112/1,023,984 bytes, 39.1%). Enabled-session logic was exercised in host mocks only; separately validate/compile the isolated enabled test configuration before testing disconnected hardware. HA helper
and actual device wiring/runtime are unverified. No firmware deployed.

## Utility Meter

Sources: [utility-meter.yaml](../utility-meter.yaml), [utility-meter-package.yaml](../utility-meter-package.yaml), [wiring drawing](../utility-meter-wiring.svg). ESP32 DevKit; CC1101; shared RF scanner.

### Implemented capabilities

- Uses the [shared RF scanner features and backlog](#shared-rf-scanner-package) below.
- Board-specific SPI and GDO0 pin assignments, gas target configured, water target disabled.

### Board-specific backlog

| ID | Priority | Status | Improvement/acceptance criteria |
|---|---|---|---|
| UTM-01 | Medium | Open – verify | Confirm pin mapping, CC1101 physical receiver wiring and reception on this board. |

## Utility Meter S3 Zero

Sources: [utility-meter-s3-zero.yaml](../utility-meter-s3-zero.yaml), [utility-meter-package.yaml](../utility-meter-package.yaml), [wiring drawing](../utility-meter-wiring.svg). ESP32-S3 Zero alternative, DevKitC board definition.

### Implemented capabilities

- Same [shared RF scanner features and backlog](#shared-rf-scanner-package) as Utility Meter, with S3-specific SPI/GDO0 assignments.
- Gas target configured; water target disabled.

### Board-specific backlog

| ID | Priority | Status | Improvement/acceptance criteria |
|---|---|---|---|
| S3Z-01 | High | Open – verify | Confirm Ebyte kit physical GDO0/header routing before relying on the wiring drawing; entrypoint documents the header pin 9/PC0 reset-versus-GDO0 discrepancy. Verify reception on actual hardware. |

### Shared RF scanner package

Source: [utility-meter-package.yaml](../utility-meter-package.yaml).

Implemented in both variant builds:

- CC1101/rtl_433 receive-only discovery scanner; 79 scan points (900–928 MHz general points plus Neptune R900 sequence), default 12-second dwell.
- SCM/ERT gas packet targeting with specific gas meter ID; totals in ft³ and CCF.
- Neptune R900 targeted water decoding, BCD consumption, configurable persistent gallon scale/offset, raw counter, total gallons and leak/backflow flags. **Water target is currently 0 (disabled)** on both entrypoints.
- RF frequency, last packet/discovery/target match, raw JSON and seconds since any RF packet.
- No motorized shutoff valve control in these scanner entrypoints.

| ID | Priority | Status | Improvement/acceptance criteria |
|---|---|---|---|
| RF-01 | High | Open – verify | Identify water meter ID from captured RF logs and verify its protocol before enabling water targeting. |
| RF-02 | High | Open – verify | Compare decoded gas/water consumption, scale and offset against physical meter readings before trusting totals; verify leak/backflow flag semantics. |
| RF-03 | Medium | Open – proposed | Add per-target last-seen age and stale meter status; current freshness sensor measures any detected RF packet, not each target. |
| RF-04 | Medium | Open – proposed | Tune scan frequency/dwell from real reception history; distinguish broad discovery from steady-state monitoring. Existing RF scanning is already implemented. |

## Shared packages and CI

Every current device uses [common.yaml](../common.yaml), [sensors.yaml](../sensors.yaml) and [buttons.yaml]. Shared functions: Wi-Fi and fallback AP, API/time, logger, manual OTA support, local web server, captive portal, status, uptime, network info, ESPHome version, restart/safe mode/factory reset. Fireplace overrides the web server, captive portal and fallback AP off and requires encrypted native OTA. Device-specific API encryption is configured in every entrypoint. Garage AIO and Aquasure additionally use lights; Aquasure uses BLE proxy. [VL53L0X](../vl53l0x.yaml) is currently unreferenced.

Development: [workflow and local testing instructions](../development/README.md); pinned ESPHome Docker 2026.12.2, isolated local-package resolution (both shorthand and named single-file `ref: main` / `refresh: always` mappings), dummy secrets, caching and independent builds. CI never deploys firmware. Local staging regression tests passed; latest repository-wide CI passed at [5c49cd9](https://github.com/schettada/esphome/commit/5c49cd991a3786cb720c32bb73b15a0fa1542c30).

| ID | Priority | Status | Improvement/acceptance criteria |
|---|---|---|---|
| SYS-01 | Medium | Open – proposed | Review unreferenced optional packages and pin external RF component revisions for reproducible builds. Do not assume unused modules are covered by device CI. |
| SYS-02 | High | Open – proposed | Review shared web/captive-portal/OTA authentication and recovery for other devices. Fireplace uses device-local overrides (FIR-05); no shared service changes approved. |

New projects not yet represented by a root device YAML should be added here as planned projects once their scope is established; do not imply CI or deployment coverage until an entrypoint exists.
