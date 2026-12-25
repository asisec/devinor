# Schematic review

Date: 2026-12-25. Boards: `devinor-main-board` (P1–P15, 499 parts, 319 nets) and `devinor-handlebar-board` (H1–H4, 102 parts, 72 nets).

## Result

| Check | Main board | Handlebar board |
|---|---|---|
| EasyEDA ERC | 0 records | 0 records |
| Rule review (`easyeda-schematic-review`, strict) | 498 records, no fault left | 111 records, no fault left |
| Open pins without a no-connect mark | 0 of 198 | 0 of 38 |
| Nets with a single pin | 0 | 0 |

The rule review does not reach zero records: the tool works with pin and net names. Every remaining P0, P1 and P2 record was compared with the netlist and the data sheet; the reasons are below.

## Fault found and fixed

The USB lines of the three service connectors had no ESD protection (R054).

| Board | Connector | Added | Note |
|---|---|---|---|
| Main, P11 | J13 (LTE) | U35 TPD4E05U06 | SIMCom asks for less than 1 pF; this part has 0.5 pF (typical). Also protects `LTE_VBUS` and `LTE_BOOT`. |
| Main, P13 | J16 (camera module) | D29 USBLC6-2SC6 | Same part as on the camera ports |
| Handlebar, H2 | J3 (ESP32-C6) | D7 USBLC6-2SC6 | Full-speed USB |

## Records kept, with the reason

### Main board

| Rule | Level | Subject | Reason |
|---|---|---|---|
| R029 | P0 | GND "power conflict" | Caused by U9.20 `VREF-`, which belongs on ground |
| R046 | P0 | U12.7 `RES` on GND | LIS2DUX12 data sheet: connect to GND |
| R006 | P1 | U21.97, U21.99, U21.110 | Supply input of the unused GNSS part; `VDD_AUX` and `USIM2_VDD` are unused outputs |
| R006 | P1 | J11.6 `VPP` | Not used by the SIM card |
| R006 | P1 | U23.15 `VIO_SEL` | Open selects the 3.3 V supply |
| R006 | P1 | U27.76 `VCC3V3_RTC` | The module feeds it from its own 3.3 V through a diode; only for a backup cell |
| R008 | P2 | U21 `LTE_KEY`, `LTE_VBUS`; U23.14; U27 `CAM_1V8` | A key input, a service-only detection input, a filtered antenna supply (C154, C155) and a module output |
| R010 | P2 | U8.2, U9.14, U14.18, U21.16 | Push-pull output; internal pull-up with C85; tied to the supply as the data sheet asks; internal 50 kΩ pull-up |
| R012 | P2 | X3 without load capacitors | The CH334R application circuits show the crystal without capacitors |
| R055 | P2 | `ADS_*` lines | Both sides are 3.3 V; the tool reads `3V3A` as 3 V |
| R055 | P2 | `*_18` lines | They pass through the level shifter U22 |

### Handlebar board

| Rule | Level | Subject | Reason |
|---|---|---|---|
| R046 | P0 | U11.7 `RES` on GND | LIS2DUX12 data sheet: connect to GND |
| R009 | P1 | `DISP_SCL`, `DISP_SDA` pull-ups | R31 and R32 (4.7 kΩ) go to `DISP_3V3` |
| R007 | P2 | `NFC_VDD` without a source | Made by the regulator inside the PN7160 |

### P3 records

| Rule | Main | Handlebar | Subject |
|---|---|---|---|
| R020 | 355 | 81 | Similar net names, such as `CAM1_DP` and `CAM2_DP`; intended |
| R016 | 93 | 18 | Parts identified by part number instead of a value |
| R025 | 16 | 4 | No test point on a supply net; decide in the layout |
| R018 | 4 | 3 | Parts left out on purpose (tuning places, NFC coil) |
| R023 | 2 | 1 | Supplies made on the board, not inputs |
| R019 | 1 | 0 | U27 is not sold by LCSC; it is bought separately |

## Rules for the firmware

- TCA8418 (U5, handlebar): eight unused row and column pins are open and rely on the internal pull-ups, which are on after reset. Do not turn them off (`GPIO_PULL1`–`GPIO_PULL3` bits stay 0 for these pins).
- Main board: keep the `ADS_*` lines at 0 while `LC_PWR_EN` = 0.

## Method and limits

- The tool mistook 156 of the 160 resistors on the main board and all 32 on the handlebar board for ICs, because the word "Thick" in "Thick Film Resistor" contains "ic". The part type field was corrected in a temporary copy of the netlist; the schematic and the tool were not changed.
- The AI packets of the tool were not used. Instead, the connections of all 19 pages were read page by page and the open points were checked in the data sheets.
- The added parts are not in the simulated circuits, so the simulations were not repeated.
- Nothing was measured on a real board.
