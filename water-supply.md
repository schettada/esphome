# Water Supply

ESPHome configuration for the Lonely Binary ESP32-S3 Gold Edition N16R8 with the FPC screw-terminal base. Home Assistant gets a valve, estimated flow in US gal/min, and cumulative usage in US gallons for each installed channel.

## Parts

- [Lonely Binary ESP32-S3 and screw-terminal base](https://lonelybinary.com/en-us/products/esp32-s3-n16r8-dev-board-screw-terminal-base-fpc-port), powered by USB-C.
- One [DAE AS200U-75P](https://daecontrol.com/wp-content/uploads/2025/02/AS200U-75P-Datasheet-1.6g.pdf) cold-water meter per channel. Its two-wire reed contact produces one pulse per US gallon. Its included couplings are ¾-inch NPT.
- One [U.S. Solid USS-MSV00203, ¾-inch NPT stainless steel (Amazon)](https://www.amazon.com/dp/B0BQBXS2K1) per channel, with a 12 V DC supply. Select the NPT variant to match NPT plumbing. Size the supply and circuit protection for all actuators that may move together.
- One active-high, 3.3 V logic-compatible relay module per valve with a normally open dry contact rated for the valve's DC load. The [Adafruit STEMMA 4409](https://www.adafruit.com/product/4409) and its matching three-wire cable are a solder-free option. Use a 4.7–10 kΩ meter pull-up and a 10 kΩ relay signal pull-down per channel. Use an enclosure and strain relief suitable for the installation.

**Drinking water and whole-house mains:** U.S. Solid says the original [½-inch brass USS-MSV00214](https://ussolid.com/products/motorized-ball-valve-1-2-brass-electrical-ball-valve-full-port-9-24v-ac-dc-and-3-wire-1-way-setup-by-u-s-solid-html) contains lead and must be kept off drinking-water lines. DAE lists the AS200U-75P as uncertified to NSF 61. The [¾-inch stainless USS-MSV00203](https://ussolid.com/products/motorized-ball-valve-3-4-stainless-steel-electrical-ball-valve-with-manual-function-full-port-9-24v-ac-dc-and-3-wire-setup-by-u-s-solid-html) and DAE's [¾-inch MJ-75](https://daecontrols.com/downloads/MJ-75%20Datasheet%201.2.pdf) are manufacturer-listed NSF 61 options with the same control and pulse interfaces. For a main line, size both parts for the actual pipe and required flow, and use parts and fittings approved for the installation. Retain an accessible manual shutoff.

## Wire each channel

Read the GPIO numbers on the [screw-terminal base silkscreen](https://learn.lonelybinary.com/pinouts/s3screw). Keep the FPC connector free because a display can share these signals.

| Connection | Main | Secondary |
| --- | --- | --- |
| Meter reed lead 1 | GPIO4 | GPIO6 |
| Meter reed lead 2 | ESP32 GND | ESP32 GND |
| Meter pull-up | GPIO4 to 3V3 | GPIO6 to 3V3 |
| Relay logic input | GPIO5 | GPIO7 |
| Relay signal pull-down | GPIO5 to GND | GPIO7 to GND |
| Relay logic ground | ESP32 GND | ESP32 GND |
| Relay module power for the STEMMA 4409 | ESP32 5V | ESP32 5V |

The reed wires can be swapped. The firmware counts contact closures with a 25 ms debounce. Keep the reed cable away from valve power wiring. Power the ESP32 over USB-C when using the board's 5 V terminal as an output to the relay modules.

For each [three-wire positive-break actuator](https://manuals.plus/m/96cac4c1f42a8e4f9006016de2b31b355d8da0dd74e3e76aed5dfc7e13aecbe3), check the diagram on the actual unit before wiring:

| Valve or relay connection | Connect to |
| --- | --- |
| Valve red | Fused +12 V DC |
| Valve blue | 12 V DC negative |
| Relay COM | Fused +12 V DC |
| Relay NO | Valve yellow |
| Relay NC | Leave open |

The normally open contact applies +12 V to yellow to drive the valve open. Removing that signal drives it closed while red and blue still have power. Keep the 12 V side on the relay contact side and the valve supply isolated from the ESP32 pins. Use a separate relay output for each actuator.

## Install and verify

1. Copy [water-supply.yaml](water-supply.yaml) and [water-supply-channel.yaml](water-supply-channel.yaml) into the ESPHome configuration directory. They use the repository's shared common, sensor and button packages.
2. Set the existing `wifi_ssid`, `wifi_password`, `domain` and `ap_password` secrets and add `water_supply__encryption_key`. Generate the key with `openssl rand -base64 32`. The native API and OTA share the key. Use ESPHome 2026.11.2 or newer.
3. For two channels, uncomment the `secondary_supply` include and its indented settings in `water-supply.yaml`. Leave the gallons-per-pulse substitutions at 1.0 for either listed meter. Set the appropriate scale before first use if you change meter models.
4. Flash the device using the board's USB-UART port and add it to the ESPHome integration in Home Assistant. Bench-test open and close before plumbing it in. Confirm the valve closes after an ESP32 reset while the valve's 12 V supply stays powered.
5. Briefly jumper each installed meter input to ESP32 GND for roughly half a second to simulate a pulse. Verify the corresponding usage increases by one gallon per closure and no other channel changes. After installation, compare against the meter dial while running several gallons.

## Reading and operating the device

- The valve entity displays the last command. Use the actuator indicator or verify flow to confirm movement. At startup or reset, the relay defaults off and commands closed if the valve has power. A complete actuator power outage leaves it where it was. Wi-Fi and Home Assistant disconnects alone leave control and pulse counting running on the device.
- Total usage is counted from installation. The ESP32 batches flash writes at one-minute intervals. An abrupt power loss can discard recent pulses, and water that flows with the ESP32 off is recorded only by the mechanical meter. A factory reset clears the electronic total.
- Flow is estimated from the time between two pulses. After three minutes without a pulse, the flow sensor drops to zero. A one-gallon pulse meter can take several minutes to report low flow and can miss very slow flow on the live reading, even as the usage total accumulates.
- Add each **Water Usage** entity as a water source in the Home Assistant Energy dashboard if you want daily and monthly history.
