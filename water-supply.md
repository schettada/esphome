# Water Supply

ESPHome configuration for the Lonely Binary ESP32-S3 Gold Edition N16R8 with the FPC screw-terminal base. Home Assistant gets a valve, estimated flow in US gal/min, and cumulative usage in US gallons for each installed channel.

## Parts and purchase links

Choose one meter per channel. Both listed meters use ¾-inch NPT couplings and a two-wire dry-contact reed switch that sends one pulse per US gallon.

| Part | One channel | Two channels | Purchase link |
| --- | ---: | ---: | --- |
| Lonely Binary ESP32-S3 N16R8 with FPC screw-terminal base and USB-C cable | 1 | 1 | [Amazon](https://www.amazon.com/dp/B0H3H3FQHL) · [Lonely Binary](https://lonelybinary.com/en-us/products/esp32-s3-n16r8-dev-board-screw-terminal-base-fpc-port) |
| U.S. Solid USS-MSV00203 stainless valve, ¾-inch NPT, NSF 61 | 1 | 2 | [Amazon](https://www.amazon.com/dp/B0BQBXS2K1) · [U.S. Solid specifications](https://ussolid.com/products/motorized-ball-valve-3-4-stainless-steel-electrical-ball-valve-with-manual-function-full-port-9-24v-ac-dc-and-3-wire-setup-by-u-s-solid-html) |
| DAE MJ-75n, NSF 61 drinking-water pulse meter | 1 | 2 | [Amazon](https://www.amazon.com/dp/B09FY41YDD) · [DAE Controls](https://daecontrol.com/product/dae-mj-75n-ntep-nsf61-lead-free-potable-water-meter-3-4-npt-couplings-pulse-output-gallon/) |
| DAE AS200U-75P, alternative cold-water pulse meter for non-drinking water | 1 | 2 | [Amazon](https://www.amazon.com/dp/B01DAZOQO2) · [DAE specifications](https://daecontrol.com/wp-content/uploads/2025/02/AS200U-75P-Datasheet-1.6g.pdf) |
| SunFounder 2C-5V two-channel active-low relay board | 1 | 1 | [Amazon](https://www.amazon.com/dp/B00E0NTPP4) · [SunFounder](https://www.sunfounder.com/products/2-channel-dc-5v-relay-module-low-level-trigger) |
| 2N3904 NPN transistor, through-hole TO-92 | 1 | 2 | [Amazon search](https://www.amazon.com/s?k=2N3904%20NPN%20transistor%20TO-92) |
| 1 kΩ through-hole base resistor | 1 | 2 | [Amazon search](https://www.amazon.com/s?k=1k%20ohm%201%2F4%20watt%20through%20hole%20resistors) |
| 2.54 mm female jumper leads for the relay board header | As needed | As needed | [Amazon search](https://www.amazon.com/s?k=2.54mm%20female%20to%20male%20jumper%20wires) |
| 10 kΩ resistors, one meter pull-up and one relay signal pull-down per channel | 2 | 4 | [Amazon search](https://www.amazon.com/s?k=10k%20ohm%201%2F4%20watt%20through%20hole%20resistors) · [Adafruit 2784, pack of 25](https://www.adafruit.com/product/2784) |
| PlusRoc 12/24 V to 5 V, 3 A buck converter, open-wire version | 1 | 1 | [Amazon](https://www.amazon.com/dp/B09DGDJHYM) |
| Regulated 12 V DC, 2 A wall supply, center-positive 5.5 × 2.1 mm barrel plug | 1 | 1 | [Amazon](https://www.amazon.com/dp/B0DBPH29GR) · [Amazon search](https://www.amazon.com/s?k=UL%20listed%2012V%202A%20regulated%20center%20positive%205.5%20x%202.1mm%20DC%20power%20adapter) |
| 2.1 mm female DC barrel jack to screw terminals for that supply | 1 | 1 | [Amazon search](https://www.amazon.com/s?k=5.5%20x%202.1mm%20female%20DC%20barrel%20jack%20screw%20terminal%20adapter) · [Adafruit 368](https://www.adafruit.com/product/368) |
| Inline ATO fuse holder and 2 A DC fuse for the shared 12 V feed | 1 set | 1 set | [Amazon search](https://www.amazon.com/s?k=Littelfuse%20FHAC0001LXN%20inline%20ATO%20fuse%20holder) · [Littelfuse holder](https://www.digikey.com/en/products/detail/littelfuse-commercial-vehicle-products/FHAC0001LXN/3429239) · [Amazon search](https://www.amazon.com/s?k=Littelfuse%200287002%20ATO%202%20amp%20fuse) · [Littelfuse fuse](https://www.digikey.com/en/products/detail/littelfuse-inc/0287002-PXCN/3102552) |
| Stranded hookup wire and splice connectors | As needed | As needed | [Amazon search](https://www.amazon.com/s?k=22%20AWG%20stranded%20hookup%20wire) · [22 AWG wire](https://www.adafruit.com/product/3175) · [Amazon WAGO 221-413](https://www.amazon.com/dp/B017NQWDY4) · [WAGO 221-413](https://www.wago.com/us/wire-splicing-connectors/compact-splicing-connector/p/221-413) |
| Nonmetallic enclosure and cable glands | 1 enclosure, glands as needed | 1 enclosure, glands as needed | [Amazon search](https://www.amazon.com/s?k=Hammond%201554H2GY%20polycarbonate%20enclosure) · [Hammond enclosure example](https://www.hammfg.com/part/1554H2GY) · [Amazon search](https://www.amazon.com/s?k=PG7%20nylon%20cable%20gland%203-4.3mm) · [PG-7 gland example](https://www.adafruit.com/product/762) |

Amazon search links are used where an exact listing could not be verified. Match the part number or listed specs before ordering.

Select the valve's NPT variant to match NPT plumbing. Size the enclosure to fit the controller, relays and connectors, and choose glands to match the cable jackets. Use wire, terminals and circuit protection rated for the installation.

**Drinking water and whole-house mains.** Use the NSF 61 valve and MJ-75n meter listed above. The original [½-inch brass USS-MSV00214](https://ussolid.com/products/motorized-ball-valve-1-2-brass-electrical-ball-valve-full-port-9-24v-ac-dc-and-3-wire-1-way-setup-by-u-s-solid-html) contains lead, and DAE lists the AS200U-75P as uncertified to NSF 61. Fittings, adapters and the manual shutoff depend on your existing pipe size and material. Size these parts for the required flow, use fittings approved for the installation, and retain an accessible manual shutoff. [NSF-listed stainless plumbing fittings](https://info.nsf.org/Certified/PwsComponents/Listings.asp?MaterialType=SS&Standard=061)

### Printed enclosure connectors

| Part | One channel | Two channels | Purchase links |
| --- | ---: | ---: | --- |
| 5.5 × 2.1 mm female barrel jack, at least 2 A DC | 1 | 1 | [LEIFENY 5.5 × 2.1 mm panel jack](https://www.leifeny.com/shop/4/) · [Amazon search](https://www.amazon.com/s?k=LEIFENY+30PCS+5.5x2.1mm+DC+Power+Jack+3A+24V) |
| GX12-2 meter bulkhead and matching cable plug | 1 set | 2 sets | [Abra GX12-2 matched set](https://abra-electronics.com/interconnects/connectors/aviation-connectors/gx12-2-pin-12mm-male-and-female-connector-kit.html?sl=en) · [Amazon search](https://www.amazon.com/s?k=GX12-2+12mm+2+pin+panel+mount+plug+socket+pair) |
| Reverse GX16-3 valve bulkhead with recessed female contacts and matching male cable plug | 1 set | 2 sets | [Renhotec GX16-B-3-S panel socket](https://renhotec-industrial.com/product/gx16-reverse-type-female-socket-solder-silver) · [GX16-A-3-P cable plug](https://renhotec-industrial.com/product/gx16-reverse-type-male-plug-threaded-cable-mount-solder-silver) · [Amazon search](https://www.amazon.com/s?k=reverse+GX16+3+pin+female+panel+socket+male+cable+plug) |

Use the panel barrel jack in place of the barrel-to-screw-terminal adapter when building the printed enclosure. Print the connector test coupon first. Its nominal holes are 8.2 mm for the DC jack, 12.3 mm for the GX12-2 and 16.3 mm for the GX16-3. Match the threaded body and check nut engagement through the 3 mm panel. For the valve, select the three-pin reverse-gender pair so energized case-side contacts are recessed. Disconnect 12 V before unplugging the valve.

## Wiring drawing

![Wiring schematic for the shared power supply, main channel, and optional secondary channel](water-supply-wiring.svg)

[Open the full-size wiring drawing](water-supply-wiring.svg).

### Connected layout

![Connected wiring layout for the main meter and valve, with second-channel pin assignments](water-supply-layout.svg)

[Open the full-size connected layout](water-supply-layout.svg).

## Power from one 12 V supply

The fused 12 V branch powers the valve actuators and feeds the buck converter. The converter's 5 V output powers the ESP32 and the SunFounder relay board. The relay contacts switch 12 V to each valve's yellow control wire.

| From | To |
| --- | --- |
| 12 V adapter positive | Inline fuse input |
| Fused +12 V | Buck IN+ and each valve red lead and relay COM |
| 12 V adapter negative | Buck IN− and each valve blue lead |
| Buck OUT+ (5 V) | ESP32 base 5V terminal and relay board VCC |
| Buck OUT− | ESP32 GND and relay board GND |

Follow the markings for IN and OUT on the converter and measure its output with a multimeter before connecting the ESP32 or relays. Feed the regulated output into the base's [5V terminal](https://learn.lonelybinary.com/boards/esp32-s3/powering-the-board). Use the 3V3 terminal for the meter pull-ups. Keep +12 V on the converter input and valve circuit. The 2 A adapter is sized for the listed controller and one or two valve channels, within the expected load of this build.

## Wire each channel

Read the GPIO numbers on the [screw-terminal base silkscreen](https://learn.lonelybinary.com/pinouts/s3screw). Keep the FPC connector free because a display can share these signals.

| Connection | Main | Secondary |
| --- | --- | --- |
| Meter reed lead 1 | GPIO4 | GPIO6 |
| Meter reed lead 2 | ESP32 GND | ESP32 GND |
| Meter pull-up | GPIO4 to 3V3 | GPIO6 to 3V3 |
| GPIO through 1 kΩ to 2N3904 base | GPIO5 | GPIO7 |
| 2N3904 collector to relay input | IN1 | IN2 |
| 2N3904 emitter | Shared GND | Shared GND |
| 10 kΩ pull-down from GPIO to ground | GPIO5 to GND | GPIO7 to GND |
| Relay contact bank | Channel 1 | Channel 2 |

Use a single SunFounder board for both channels. Power VCC and GND from the 5 V buck output, and leave the VCC–JD-VCC jumper installed if your board has one. Verify the transistor's base, collector and emitter against its supplier pinout. A high GPIO turns on the transistor, which pulls the relay's active-low input to ground. The ESPHome output therefore stays active-high.

The reed wires can be swapped. The firmware counts contact closures with a 25 ms debounce. Keep the reed cable away from valve power wiring.

For each [three-wire positive-break actuator](https://manuals.plus/m/96cac4c1f42a8e4f9006016de2b31b355d8da0dd74e3e76aed5dfc7e13aecbe3), check the diagram on the actual unit before wiring:

| Valve or relay connection | Connect to |
| --- | --- |
| Valve red | Fused +12 V DC |
| Valve blue | 12 V DC negative |
| Relay COM | Fused +12 V DC |
| Relay NO | Valve yellow |
| Relay NC | Leave open |

The normally open contact applies +12 V to yellow to drive the valve open. Removing that signal drives it closed while red and blue still have power. Keep +12 V away from the ESP32 and the relay module's logic-side pins. Use a separate relay output for each actuator.

## Install and verify

1. Copy [water-supply.yaml](water-supply.yaml) and [water-supply-channel.yaml](water-supply-channel.yaml) into the ESPHome configuration directory. They use the repository's shared common, sensor and button packages.
2. Set the existing `wifi_ssid`, `wifi_password`, `domain` and `ap_password` secrets and add `water_supply__encryption_key`. Generate the key with `openssl rand -base64 32`. The native API and OTA share the key. Use ESPHome 2026.11.2 or newer.
3. For two channels, uncomment the `secondary_supply` include and its indented settings in `water-supply.yaml`. Leave the gallons-per-pulse substitutions at 1.0 for either listed meter. Set the appropriate scale before first use if you change meter models.
4. Switch off the 12 V supply and disconnect the buck's 5 V feed from the board before connecting a computer for USB flashing. Flash using the board's USB-UART port and add it to the ESPHome integration in Home Assistant. Unplug the USB cable and reconnect the buck feed for normal operation. With the valve leads disconnected, confirm the relays stay off at power-up and reset. Bench-test open and close before plumbing it in. Confirm the valve closes after an ESP32 reset while the valve's 12 V supply stays powered.
5. Briefly jumper each installed meter input to ESP32 GND for roughly half a second to simulate a pulse. Verify the corresponding usage increases by one gallon per closure and no other channel changes. After installation, compare against the meter dial while running several gallons.

## Reading and operating the device

- The valve entity displays the last command. Use the actuator indicator or verify flow to confirm movement. At startup or reset, the relay defaults off and commands closed if the valve has power. A complete actuator power outage leaves it where it was. Wi-Fi and Home Assistant disconnects alone leave control and pulse counting running on the device.
- Total usage is counted from installation. The ESP32 batches flash writes at one-minute intervals. An abrupt power loss can discard recent pulses, and water that flows with the ESP32 off is recorded only by the mechanical meter. A factory reset clears the electronic total.
- Flow is estimated from the time between two pulses. After three minutes without a pulse, the flow sensor drops to zero. A one-gallon pulse meter can take several minutes to report low flow and can miss very slow flow on the live reading, even as the usage total accumulates.
- Add each **Water Usage** entity as a water source in the Home Assistant Energy dashboard if you want daily and monthly history.
