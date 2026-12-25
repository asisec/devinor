# Manufacturing files

Date: 2026-12-25. Made from the EasyEDA projects in `hardware/`. **Nothing has been ordered, manufactured or measured.** An order is placed only with the owner's approval.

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
| Vias in the cooling pads | Filled and capped, if offered | Filled and capped, if offered |
| Assembly | Standard, top side | Standard, top side |

- The stackup decides the impedance of the USB and antenna lines. `JLC061611-2116` has 0.109 mm between the top layer and inner 1 (dielectric constant 4.16): 88–101 Ω for the USB pairs and 52 Ω for the antenna lines (own calculation; it reads about 5 % low). If 0.5 oz inner copper is ordered, use `JLC06161H-3313` (0.0994 mm, 4.1): 85–97 Ω and 50 Ω. Do not use a stackup with 0.2 mm there.
- The main board has 151 vias in 32 cooling and ground pads. They are covered on the bottom side. If they are not filled, some solder can flow into them.
- Standard assembly is required: LSM6DSV32XTR and A7672E-FASE (main board) and LIS2DUX12TR (handlebar board) are not available for economic assembly.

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
| NFC coil | Handlebar | Not chosen yet; about 1.0 µH, connected to `ANT1` |

`ANT1` is marked "not in BOM" in the EasyEDA project and was added to the parts list here. When the files are exported again, it has to be added again.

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

Parts cost at the listed unit prices: about 119 USD for the main board and 21 USD for the handlebar board. Not included: the boards, assembly, fees for extended parts (101 and 26 different parts), U27, the NFC coil, shipping and customs.

## Housing

The main board needs electrically insulating thermal pads between its bottom side and the aluminium housing. Without them the hottest place is estimated at 76 K above the inside air at full load, with them at 32 K above the housing. Positions, measured from the lower left corner of the board:

| Area | X | Y |
|---|---|---|
| 12 V and 5 V converters | 12–48 mm | 24–72 mm |
| Battery input | 12–44 mm | 4–22 mm |
| Amplifier supply | 80–106 mm | 22–42 mm |

These are calculated values with assumed part losses. The temperature must be measured on the first sample. Details: `docs/simulation-report.html`.
