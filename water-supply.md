# Water Supply

ESPHome configuration for the Lonely Binary ESP32-S3 Gold Edition N16R8 with the FPC screw-terminal base. Home Assistant gets a valve, estimated flow in US gal/min, and cumulative usage in US gallons for each installed channel.

## Parts and purchase links

Choose one meter per channel. Both listed meters use ¾-inch NPT couplings and a two-wire dry-contact reed switch that sends one pulse per US gallon.

| Part | One channel | Two channels | Purchase link |
| --- | ---: | ---: | --- |
| Lonely Binary ESP32-S3 N16R8 with FPC screw-terminal base and USB-C cable | 1 | 1 | [Amazon](https://www.amazon.com/dp/B0H3H3FQHL) · [Lonely Binary](https://lonelybinary.com/en-us/products/esp32-s3-n16r8-dev-board-screw-terminal-base-fpc-port) |
| U.S. Solid USS-MSV00203 stainless valve, ¾-inch NPT, NSF 61 | 1 | 2 | [Amazon](https://www.amazon.com/dp/B0BQBXS2K1) · [U.S. Solid specifications](https://ussolid.com/products/motorized-ball-valve-3-4-stainless-steel-electrical-ball-valve-with-manual-function-full-port-9-24v-ac-dc-and-3-wire-setup-by-u-s-solid-html) |
| DAE MJ-75n, NSF 61 drinking-water pulse meter | 1 | 2 | [DAE Controls](https://daecontrol.com/product/dae-mj-75n-ntep-nsf61-lead-free-potable-water-meter-3-4-npt-couplings-pulse-output-gallon/) |
| DAE AS200U-75P, alternative cold-water pulse meter for non-drinking water | 1 | 2 | [Amazon](https://www.amazon.com/dp/B01DAZOQO2) · [DAE specifications](https://daecontrol.com/wp-content/uploads/2025/02/AS200U-75P-Datasheet-1.6g.pdf) |
| Adafruit STEMMA 4409 active-high relay with normally open dry contact | 1 | 2 | [Adafruit](https://www.adafruit.com/product/4409) |
| JST-PH 2 mm three-pin relay cable with male leads | 1 | 2 | [Adafruit 3893](https://www.adafruit.com/product/3893) |
| 10 kΩ resistors, one meter pull-up and one relay signal pull-down per channel | 2 | 4 | [Adafruit 2784, pack of 25](https://www.adafruit.com/product/2784) |
| 5 V USB-C wall supply for the controller and relay modules | 1 | 1 | [Adafruit 5802](https://www.adafruit.com/product/5802) |
| Regulated 12 V DC, 1 A supply for the listed valve model | 1 | 1 | [Adafruit 798](https://www.adafruit.com/product/798) |
| 2.1 mm female DC barrel jack to screw terminals for that supply | 1 | 1 | [Adafruit 368](https://www.adafruit.com/product/368) |
| Inline ATO fuse holder and 1 A DC fuse for the shared valve supply | 1 set | 1 set | [Littelfuse holder](https://www.digikey.com/en/products/detail/littelfuse-commercial-vehicle-products/FHAC0001LXN/3429239) · [Littelfuse fuse](https://www.digikey.com/en/products/detail/littelfuse-inc/0287001-PXCN/3102551) |
| Stranded hookup wire and splice connectors | As needed | As needed | [22 AWG wire](https://www.adafruit.com/product/3175) · [WAGO 221-413](https://www.wago.com/us/wire-splicing-connectors/compact-splicing-connector/p/221-413) |
| Nonmetallic enclosure and cable glands | 1 enclosure, glands as needed | 1 enclosure, glands as needed | [Hammond enclosure example](https://www.hammfg.com/part/1554H2GY) · [PG-7 gland example](https://www.adafruit.com/product/762) |

Select the valve's NPT variant to match NPT plumbing. Size the enclosure to fit the controller, relays and connectors, and choose glands to match the cable jackets. Use wire, terminals and circuit protection rated for the installation.

**Drinking water and whole-house mains.** Use the NSF 61 valve and MJ-75n meter listed above. The original [½-inch brass USS-MSV00214](https://ussolid.com/products/motorized-ball-valve-1-2-brass-electrical-ball-valve-full-port-9-24v-ac-dc-and-3-wire-1-way-setup-by-u-s-solid-html) contains lead, and DAE lists the AS200U-75P as uncertified to NSF 61. Fittings, adapters and the manual shutoff depend on your existing pipe size and material. Size these parts for the required flow, use fittings approved for the installation, and retain an accessible manual shutoff. [NSF-listed stainless plumbing fittings](https://info.nsf.org/Certified/PwsComponents/Listings.asp?MaterialType=SS&Standard=061)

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
