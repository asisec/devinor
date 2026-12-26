# Manufacturing files

Date: 2026-12-26. Made from the EasyEDA projects in `hardware/`. **Nothing has been ordered, manufactured or measured.** An order is placed only with the owner's approval.

| | Main board | Handlebar board |
|---|---|---|
| Gerber and drill files | `devinor-main-board-gerber.zip` | `devinor-handlebar-board-gerber.zip` |
| Parts list (BOM) | `devinor-main-board-bom.csv` | `devinor-handlebar-board-bom.csv` |
| Placement (CPL) | `devinor-main-board-cpl.csv` | `devinor-handlebar-board-cpl.csv` |
| Parts to assemble / different parts | 494 / 158 | 100 / 48 |

## Order settings (JLCPCB)

| Setting | Main board | Handlebar board |
|---|---|---|
| Size | 160 × 110 mm | 78 × 54 mm |
| Layers, thickness | 6, 1.6 mm | 4, 1.6 mm |
| Outer / inner copper | 1 oz / 1 oz | 1 oz / 0.5 oz |
| Stackup | `JLC061611-2116` | `JLC04161H-7628` |
| Surface | ENIG | ENIG |
| Vias in the cooling pads | Epoxy filled and capped | Plugged (epoxy filling was not available for 4 layers on 26 December 2026) |
| Assembly | Standard, top side | Standard, top side |

- The stackup decides the impedance of the USB and antenna lines. `JLC061611-2116` has 0.109 mm between the top layer and inner 1 (dielectric constant 4.16): 88–101 Ω for the USB pairs and 52 Ω for the antenna lines (own calculation; it reads about 5 % low). If 0.5 oz inner copper is ordered, use `JLC06161H-3313` (0.0994 mm, 4.1): 85–97 Ω and 50 Ω. Do not use a stackup with 0.2 mm there.
- The main board has 151 vias in 32 cooling and ground pads. They are covered on the bottom side. If they are not filled, some solder can flow into them.
- Standard assembly is required: LSM6DSV32XTR and A7672E-FASE (main board) and LIS2DUX12TR (handlebar board) are not available for economic assembly.

## Quote for the bare boards

Read on the JLCPCB quote page on 26 December 2026, 5 boards each, ENIG, without assembly, parts, shipping and customs. JLCPCB recognised both Gerber files with the right size and layer count.

| Board | Price |
|---|---|
| Main board, 1 oz inner copper, `JLC061611-2116` | 114.08 USD |
| Main board, 0.5 oz inner copper, `JLC06161H-3313` (1.54 mm thick) | 63.00 USD |
| Handlebar board | 25.20 USD |

- Always select the stackup of the main board by hand. The default has 0.203 mm below the top layer, which gives the wrong impedance for the USB and antenna lines.
- The simulations with track resistance used 0.5 oz inner copper and passed, so the cheaper option is acceptable for the first sample.
- Standard assembly starts at 2 boards. JLCPCB adds edge rails to the handlebar board (78 × 70 mm during assembly).
- The price of assembly and parts and the placement preview need a JLCPCB login and are still open.

## Before confirming an order

1. Check the direction of every chip, diode, polarised capacitor and connector in the JLCPCB placement preview. The angles come from EasyEDA and were compared with the board, not with the JLCPCB machine.
2. Check the stock again; it changes daily.
3. Look at the part names in the Gerber preview: 12 names on the main board are only 0.7 mm high and may be hard to read. This does not affect the function.

## Not assembled by JLCPCB

| Part | Board | Reason |
|---|---|---|
| U27, Core1106 camera module | Main | Bought separately and soldered by hand; it has no solder paste opening |
| C25, R26, C148, C149 | Main | Left empty on purpose (tuning places) |
| R21, R22 | Handlebar | Left empty on purpose (tuning places) |
| NFC coil, TE Connectivity L000643-01 | Handlebar | Not found in the JLCPCB stock list; bought separately and wired to `ANT1` by hand (see "NFC coil") |

`ANT1` is marked "not in BOM" in the EasyEDA project and was added to the parts list here. When the files are exported again, it has to be added again.

## NFC coil

**TE Connectivity L000643-01**: flexible coil with ferrite and adhesive, 43.7 × 29.9 mm plus an 11 mm tail with two solder pads, 0.33 mm thick, 0.9 µH, 0.8 Ω, −40 to +85 °C ([data sheet](https://www.mouser.com/pdfDocs/L000643_A.pdf)). One per handlebar board. DigiKey Canada listed 947 pieces at 10.11 CAD each on 25 December 2026. The tuning capacitors on the board stay as they are.

1. Solder a twisted pair of at most 50 mm to the two pads and to `ANT1`; the direction does not matter. Do not use a plug-in connector, and fix the wire so that vibration cannot break it. A 150 mm wire lowers the coil current by almost half.
2. The side with the TE logo faces the card. The adhesive and the ferrite are on the back, so stick the coil to a plastic carrier behind the reader face, not to the inside of the face itself.
3. The reader face must be plastic. Keep metal away from the front, and leave as much space as possible to the handlebar board behind the coil.
4. Do not cover the antenna end of the ESP32-C6 module (U3) with the coil.

Second choice: Amphenol ST0812-11-N03-A (30 × 30 mm, 1.1 µH). It needs C28 and C29 = 150 pF instead of 180 pF.

R17 and R18 are 333 mW parts (ERJPA3J2R2V, C445778), because they carry up to about 190 mW while the transmitter is on. Do not replace them with a normal 100 mW resistor of the same size.

## Checks on these files

| Check | Main board | Handlebar board |
|---|---|---|
| Connections rebuilt from the Gerber and drill files alone, compared with the schematic | 319 nets: 0 open, 0 shorted | 72 nets: 0 open, 0 shorted |
| Solder paste on every assembled pad | Yes; none on U27 | Yes |
| Solder mask opening on every pad | Yes | Yes |
| Vias open on the bottom side | 0 of 1708 | 0 of 382 |
| Placement compared with the board | 0 differences | 0 differences |
| Parts list compared with the schematic | 0 differences | 0 differences except `ANT1` |

## Stock

Checked with jlcsearch, a third-party copy of the JLCPCB stock; most values are from 22–25 December 2026. No part was missing. The parts that run out first:

| Part | JLCPCB number | Stock | Enough for |
|---|---|---|---|
| TPS3839G33DBZR | C485802 | 436 | 436 sets |
| TCAN3413DR | C22433320 | 1502 | 751 sets |
| LM5146RGYR | C3188679 | 802 | 802 sets |
| STM32U575VGT6 | C5270988 | 821 | 821 sets |
| 436500215 | C293740 | 2134 | 1067 sets |
| TQ2SA-L2-5V-Z | C2684450 | 1078 | 1078 sets |
| A7672E-FASE | C5370391 | 1160 | 1160 sets |

Parts cost at the listed unit prices: about 119 USD for the main board and 21 USD for the handlebar board. Not included: the boards, assembly, fees for extended parts (101 and 27 different parts), U27, the NFC coil, shipping and customs.

## Housing

The main board needs electrically insulating thermal pads between its bottom side and the aluminium housing. Without them the hottest place is estimated at 76 K above the inside air at full load, with them at 32 K above the housing. Positions, measured from the lower left corner of the board:

| Area | X | Y |
|---|---|---|
| 12 V and 5 V converters | 12–48 mm | 24–72 mm |
| Battery input | 12–44 mm | 4–22 mm |
| Amplifier supply | 80–106 mm | 22–42 mm |

These are calculated values with assumed part losses. The temperature must be measured on the first sample. Details: `docs/simulation-report.html`.
