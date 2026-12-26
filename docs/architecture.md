# Electric cargo motorcycle control unit: hardware architecture

Version: 1 (23 December 2026). Status: **approved**; the schematics and PCB layouts of the main board and the handlebar board are drawn (`docs/pcb-layout.md`).
Scope: electric cargo motorcycles with 48 / 60 / 72 V batteries only.

## Assumptions

These were not specified separately; they were assumed. If any of them is wrong, the design changes.

| Topic | Assumption |
|---|---|
| Cargo capacity | Up to 500 kg |
| Market | Turkey |
| Quantity | 5 prototypes, then a series of 100+ |
| Manufacturer | JLCPCB (PCB + assembly) |
| Vehicle interface | The motor controller has an "electric lock" (key) input and there is a reverse gear signal |

## Overall structure

Two PCBs and ready-made waterproof external units:

- **Main board:** 6 layers, about 160 × 110 mm. Power, processors, LTE, audio. In an aluminium IP67 enclosure, with insulating thermal pads between the bottom side of the board and the enclosure; plastic on the antenna side.
- **Handlebar board:** 4 layers, small. ESP32-C6 controller with Bluetooth, fingerprint, NFC, keypad, small display, SOS/cancel button, motion sensor, warning LED.
  It is connected to the main board with one 6-wire cable (supply, CAN, SOS). The SOS button has its own wire, so it works even if this board is off or faulty.
- **External units:** 3x4 membrane keypad and 128x64 display on the handlebar, 4 load cells, rear-view camera + display, alarm camera, horn speaker, ultrasonic speaker, microphone, antennas.

A single main board was chosen because board-to-board connectors are the most common point of failure under vibration.

```
Battery 36–90 V ─ DC fuse ─ reverse polarity ─ TVS ─ 95 V cutoff ─┬─ LM5013 → 5 V (always on)
                                                                  └─ LM5146 → 12 V (when needed)
12 V ─ BQ24650 ─ LTO backup pack ─┐
5 V ──────────────────────────────┴─ TPS2121 ─ 3.8 V LTE / 3.3 V STM32
STM32U575 (safety, always on) ── UART ── RV1106 module (camera, only when needed)
```

Division of work: **the STM32 runs the safety functions on its own** (tip-over, emergency calls, start lock, power).
If the Linux-based camera processor crashes or is off, the emergency functions are not affected.

## Part selection

Stock was read through jlcsearch on 23 December 2026; it must be refreshed before ordering.

| Function | Choice | JLC stock | Reason |
|---|---|---|---|
| Main controller | STM32U575VGT6 | 821 | Low sleep current, −40…85 °C |
| Camera processor | Luckfox Core1106 (RV1106G3) solderable module | chip: 1844 | 1 TOPS AI, H.264/H.265; no DDR layout needed |
| Cellular | SIMCom A7672E-FASE | 1196 | LTE B1/3/5/7/8/20 + GSM 900/1800, voice |
| Positioning | u-blox MAX-M10S | 1430 | Works independently, also during a call |
| Tip-over | LSM6DSV32X + LIS2DUX12 | 3944 / 4712 | Two different sensors confirm each other |
| Load measurement | ADS124S08 | 3852 | Reads 4 cells separately; also sees an unbalanced load |
| Always-on supply | LM5013 (100 V, 3.5 A) | 20650 | Very low idle current; LTE and the handlebar board together need up to 1.28 A (stock read on 25 December 2026) |
| 12 V supply | LM5146 (100 V) | 1086 | About 40 W |
| Backup pack charging | BQ24650 | 5102 | Adjustable voltage, suits LTO |
| Power mux | TPS2121 | 27029 | Seamless switchover |
| LTE supply | TPS63020 | 19623 | Works over the full LTO voltage range |
| Audio | TAS5825P | 2786 | Enough power to drive the horn speaker |
| NFC | PN7160 | 1457 | Low-power card detection |
| Bluetooth and handlebar controller | ESP32-C6-MINI-1 | 2096 | Unlocking by phone; also runs the handlebar board |

Rejected: **LTC7801** (140 V, technically better; 10 pcs, ~$18), **LM5169** (120 V; 6 pcs),
**ESP32-P4** and **AHD camera decoder chips** (not found in the JLC search).

## Feature decisions

1. **Weight:** 4 IP68 stainless steel load cells between the cargo box and the chassis. The exact value is taken while the vehicle is stationary; while riding,
   an approximate value filtered with the accelerometer is shown. Target ±2–3% (to be verified on the prototype). The mechanical mounting kit is mandatory.
2. **Starting:** Capacitive fingerprint. Backups: NFC card, PIN, phone (Bluetooth) and a **mechanical key independent of the electronics**.
   The lock engages only while the vehicle is stationary; while riding the motor is never cut under any circumstances, including a software fault.
3. **Rear view:** A ready-made AHD camera goes straight to a waterproof display; the board only switches the supply on with the reverse gear signal.
   The picture does not depend on the processor, so there is no delay and no boot time.
4. **Tip-over:** Angle + impact + no movement are required together → spoken question and 30 s countdown → if not cancelled, SMS + location + voice call
   to the saved contacts. The SOS button also calls only the contacts. **112 is disabled in this version.**
5. **Animal repeller:** 18–25 kHz swept ultrasound + 2–8 kHz audible sound + strobe light; by button, time limited.
   Single-frequency ultrasound alone was not trusted: results in the literature are inconsistent and animals get used to it. No "guaranteed to repel" promise should be made.
6. **Alarm:** Shaking or movement → camera turns on → if a person is detected: siren, recording and pictures to the phone. 2 USB camera inputs.
   Removing the battery is a separate alarm.
7. **Energy:** See below.

## Energy budget

These are estimates; they will be measured on the prototype. The LTE standby current was taken from the document of a module in a similar class.

| Condition | Result |
|---|---|
| Alarm mode (including 10 camera events per day) | About 0.9 Wh/day |
| Drawn from the battery in 30 days | ~3% of 48 V 20 Ah, ~1% of 60 V 45 Ah |
| Backup pack | 2S2P LTO, 14.4 Wh; ~10 Wh usable |
| Emergency scenario (20 min call + 2 min siren) | ~1.2 Wh |
| Location tracking with the rest | About 3–4 weeks |

LTO was chosen because it tolerates charging in the cold and a large number of cycles (10,000+ cycles in seller data).
When the main battery falls to the low-voltage threshold, the unit releases it and runs only on the backup pack.

## Voltage range

| Pack | Fully charged |
|---|---|
| 72 V lead-acid | 88.8 V |
| 72 V LFP (24S) | 87.6 V |
| 72 V NMC (20S) | 84.0 V |
| 48 V lower limit | ~36–42 V |

The absolute maximum of the LM5013 and LM5146 is 100 V; the margin is narrow. A cutoff with a 200 V MOSFET therefore disconnects the input above 95 V,
and the unit runs on the backup pack meanwhile. This block is the first circuit to verify.

## Easily missed electric vehicle risks

1. **Regenerative braking + BMS cutoff:** When the BMS disconnects the battery, the motor rail can exceed 100 V. Measure: 95 V cutoff.
2. **DC fuse:** Ordinary automotive fuses are for 32–58 V DC; at 72 V they may fail to extinguish the arc. A fuse rated at least 125 V DC will be used.
3. **Touch hazard above 60 V:** A fully charged 60/72 V pack exceeds the common 60 V DC safe-voltage limit. The board will have a separate high-voltage zone and protection against liquids.
4. **Throttle after a crash:** The motor may keep turning on a vehicle that has tipped over. Once the tip-over is confirmed and the vehicle has stopped, the ride permission is switched off.
5. **Battery fire:** 2 temperature sensor inputs for the battery box were added; heating raises an alarm.
6. **Motor controller noise:** It disturbs the load cells, audio and GNSS. Shielded cable, differential measurement, single-point ground.
7. **Battery theft:** The battery is the valuable part of these vehicles; the removal alarm runs on the backup pack.
8. **Silent vehicle:** A pedestrian warning sound can be provided through the same speaker, without extra hardware.

## Legal (needs legal verification)

- **112:** Not in this version; it is called neither automatically nor by button. Because the same LTE module is sufficient, it can be added later
  without changing the hardware. No clear rule was found about a personal device calling 112 by itself; a legal opinion is needed before adding it.
- **SIM / IMEI:** According to a Turkcell announcement, one-to-one IMEI–SIM pairing started on 1 April 2026 for some M2M device types. To be clarified with the operator.
- **KVKK (Turkish data protection law):** Fingerprint data stays only in the sensor and never goes to the cloud. The camera needs a privacy notice.
- **Certification:** CE/RED, vehicle EMC (ECE R10) and the radio equipment cybersecurity requirements (EN 18031) must be reviewed.

## Open verifications

Still open after the PCB layout. Most need a measurement on the first sample, a document or an answer from a supplier:

- [ ] 95 V cutoff: 150 V surge test
- [ ] Core1106 / RV1106 operating temperature range (no document found)
- [ ] VoLTE voice calls with the A7672E-FASE on Turkish operators
- [ ] IP67 fingerprint module: the common R503 is only IP65
- [ ] Membrane keypad and display models: pin order, operating temperature, readability in sunlight
- [ ] NFC antenna: coil chosen (TE Connectivity L000643-01). The matching values follow the NXP guide AN13219 and are calculated start values; they must be tuned, and the reading distance measured, on the real board in its housing
- [ ] Motor controller wiring diagrams of the target vehicles; wire colours and signal levels vary by brand
- [ ] LTO cell datasheet and a supplier for series production

## Sources

- [LM5013](https://www.ti.com/product/LM5013), [LM5146](https://www.ti.com/lit/ds/symlink/lm5146.pdf), [LTC7801](https://www.analog.com/en/products/ltc7801.html), [LM5169-Q1](https://www.ti.com/product/LM5169-Q1)
- [Core1106](https://www.waveshare.com/core1106.htm), [A7672 band list](https://www.rbtronic.com.ua/simcom/LTE/A7672/A7670_SIM7070_A7672X_Series_Compatible_Design_V1.02.pdf), [EG915N standby current](https://developer.quectel.com/wp-content/uploads/2024/09/Quectel_EG915N_Series_QuecOpen_Hardware_Design_V1.1.pdf)
- [LTO cell](https://www.acada.eu/en/shop/200226-battery-cell-lto-24v-1500mah-weldable-40549/document/226), [R503](https://www.adafruit.com/products/4651)
- [Acoustic deterrence, 2024](https://informahealthcare.com/doi/full/10.1080/09524622.2024.2377552), [Habituation](https://www.mdpi.com/2673-4133/6/4/79)
- [Turkcell M2M announcement](https://www.turkcell.com.tr/hakkimizda/duyurular/btk-yeni-m2m-duzenlemeleri), [In-vehicle 112 regulation](https://www.alomaliye.com/2016/08/19/112-tabanli-arac-ici-acil-cagri-sistemleri/)
