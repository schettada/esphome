# Fireplace – proposed supervised control

Sources: [entrypoint](../fireplace.yaml), [device package](../fireplace-package.yaml),
[device register](../devices/README.md#fireplace),
[HHT owner manual 2496-981](https://downloads.hearthnhome.com/installmanuals/2496_981-DV3732BDV4236B-owner.pdf).
The models covered by this manual are DV3732-B, DV3732L-B and DV4236-B.
The exact variant is not yet confirmed. The user reports a gas fireplace with
an Acxico ESP-01 relay on the original wall-switch circuit, disconnected wall
switch, HA-only electronic control, and an independent manual gas shutoff.
The installation, relay approval, dry-contact interface, reset behaviour and
the manufacturer's safety systems have not been verified.

**Do not install the firmware on the appliance until a qualified technician
has verified the manufacturer's approved control interface, independent
accessible manual OFF, electrical/contact behaviour, and the original
appliance protections.** The manual gas isolation is not a replacement for a
normal independent manual OFF control. Do not bypass the IntelliFire system,
control the gas valve directly, automate ignition, or rely on ESPHome/HA as
a gas or flame safety system. The repository entrypoint deliberately keeps
`installation_verified: "false"` until the physical verification is separately
approved. This is just a software inhibit, not a hardware interlock, and
does not guarantee pre-initialization GPIO/contact state.

## Home Assistant prerequisite

- Install [fireplace_heartbeat.yaml](fireplace_heartbeat.yaml) into the HA
  packages directory (underscore filename with `!include_dir_named`).
  Alternatively, merge the template list into the existing HA `template:`
  configuration. Validate HA configuration and reload or restart HA.
- Verify `sensor.fireplace_ha_heartbeat` advances with a decimal Unix timestamp
  every 15 seconds in Developer Tools > States. If its actual entity ID is
  different, update the entrypoint's `ha_heartbeat_entity` substitution.
- Retain the existing device-specific API encryption secret and node name.
  The existing public Fireplace switch name and YAML ID are retained;
  the physical GPIO switch is now internal. Verify entity ID/registry and
  any existing HA automations on a disconnected test setup.
- Do not configure scheduled, occupancy-based, voice-assistant or other
  unattended ON/re-light automation. OFF requests are always permitted.
  Use the manufacturer-approved manual OFF for independent shutdown.
- There is no need for HA to send a periodic ON command. The timer is local.

## Controls

- **Fireplace**: commanded relay state, not measured flame/heating state.
  Every start requires an explicit unlock, a fresh HA heartbeat, a valid HA
  clock, Wi-Fi and a state-subscribed native API connection, and the approved
  installation gate. The default repository build refuses all ON requests.
- **Session Duration**: 15/30/45/60 minutes; defaults to 30 min each reboot.
  Set before starting. Changes and repeated ON commands during a session
  do not extend or alter its captured duration. OFF cancels the session;
  no pending delayed turn-off actions remain. No infinite setting.
- **Control Lock**: locked by default, after loss of HA health, maintenance,
  timer expiration or unexpected relay command. Unlock requires fresh HA
  health and verified installation. Unlock alone never starts a session.
  A normal manual OFF does not relock; using the lock explicitly turns OFF.
  This software control is not a physical or child-safety interlock.
- **HA Connection Healthy**: true when connected, HA time valid and both
  wall-clock and monotonic age of the last increasing heartbeat are within
  45 s (maximum 2 s future skew). An unchanged/replayed or malformed
  heartbeat cannot extend the lease. The HA helper detects transport/helper
  loss, not appliance faults, occupancy, gas flow or physical flame. Other
  state-subscribed API clients cannot substitute for fresh helper data.
- A one-second local guard requests OFF and relocks if health becomes
  invalid or the selected session expires. Detected disconnection, manual
  OFF and locking also evaluate immediately. The firmware cannot guarantee
  physical shutdown, nor the detection of an event if the MCU itself hangs.
  Recovery/reboot cannot resume a session or unlock the controller.
- **Operating Status**, **Last Shutdown Reason**: reported command state and
  most recent session stop since reboot. Maintenance and OTA-start inhibit
  further starts until reboot, even if the OTA attempt fails.

## Runtime and diagnostics

Current and remaining session time are whole minutes. They return to zero
when the session ends. Runtime Today and Lifetime Runtime are commanded
relay-on hours, not actual gas/heat measurements. Daily attribution uses
America/Denver local date (DST-aware); daily runtime is unknown without
synchronized time. Counters sample elapsed monotonic time at each command
or guard invocation; a date rollover assigns the boundary sample to the new
date, and wall-clock corrections can affect daily attribution. The single
persistent flash record is checkpointed every five minutes and best effort
on clean shutdown. ESPHome's normal preference polling/flush can add about
one minute; an abrupt loss of power may lose roughly six minutes of recent
commanded runtime. Counters begin at zero for this firmware, and use total
state class so a small rollback isn't interpreted as a new meter cycle.
Free Heap, Wi-Fi Signal and Reset Reason supplement shared diagnostics.

## Connectivity and OTA

The fireplace alone removes the shared web server, captive portal and fallback
AP, so it does not expose web-control or web OTA. It retains existing Wi-Fi
recovery and encrypted native API. Native OTA explicitly requires encryption
with the existing API key. There is no automatic firmware installation or
plaintext OTA migration exception. If the running firmware does not already
offer encrypted OTA, secure OTA will refuse that upload; use an authorized
isolated service/serial procedure only after verification. Losing the fallback
AP means no Wi-Fi reconfiguration through a recovery hotspot; a physically
accessible serial recovery path must be available.

## Bench checks (disconnected load / no appliance activation)

Use an isolated bench and a safe dummy load, not the gas appliance.
The approval gate remains false in the repository build; exercise
permitted-session cases in a separate isolated test configuration only.
Confirm manufacturer requirements and physical relay functions independently
with a qualified technician before any deployment.

1. Verify cold boot, reset, safe mode, factory reset, firmware update and power
   interruption never close the control contacts unexpectedly. GPIO0 is a
   boot-strapping pin: the original pin configuration is unchanged pending
   this test. Do not rely on `ALWAYS_OFF` alone.
2. Verify the installation inhibit, lock, missing/invalid heartbeat and
   unavailable HA all refuse ON. Test valid heartbeat + unlock with isolated
   test load, 15/30/45/60 durations, repeated ON, rejected duration change,
   OFF/ON cycles, timer expiration, lock, HA reboot, connection loss and
   recovery. Confirm only a new supervised request starts a new session.
3. Check monotonic time and displayed session duration, daily rollover,
   counter persistence, interrupted power and diagnostics. Check real flash
   usage/free heap and ability to recover securely before relying on OTA.
4. Confirm actual HA helper, existing switch ID, and no HTTP listener or
   fallback AP on the test hardware. Confirm only encrypted native OTA is
   offered. Never flash the CI image (dummy credentials).
