# PCB layout

Date: 2026-12-25. Boards: `devinor-main-board` and `devinor-handlebar-board`, sheet `PCB1` in each EasyEDA project. Nothing has been manufactured or measured yet.

![Main board, 3D](pcb/main-board-3d.png)

![Handlebar board, 3D](pcb/handlebar-board-3d.png)

Top views: [main board](pcb/main-board-top.png), [handlebar board](pcb/handlebar-board-top.png). To turn the boards in 3D, open the project in EasyEDA Pro, open `PCB1` and choose the 3D view.

## Boards

| | Main board | Handlebar board |
|---|---|---|
| Size | 160 × 110 mm | 78 × 54 mm |
| Layers | 6 | 4 |
| Parts, all on the top side | 499 | 102 |
| Tracks / vias / copper areas | 5412 / 1708 / 164 | 1010 / 382 / 29 |
| Smallest track | 0.15 mm | 0.15 mm |
| Via (pad / hole) | 0.5 / 0.3 mm | 0.5 / 0.3 mm |

| Layer | Main board | Handlebar board |
|---|---|---|
| Top | Parts, signals, supply areas, GND | Parts, signals, GND |
| Inner 1 | GND | GND |
| Inner 2 | Signals, GND | 3V3, a few signals |
| Inner 3 | Supply areas, 3V3 | – |
| Inner 4 | GND | – |
| Bottom | Signals, GND | GND, a few signals |

## Checks

| Check | Main board | Handlebar board |
|---|---|---|
| EasyEDA DRC, strict | 0 records | 0 records |
| Pads and nets compared with the schematic netlist | 1829 pads, 319 nets, 0 differences | 411 pads, 72 nets, 0 differences |
| Own geometry check (clearance, open nets) | 0 records | 0 records |
| Copy of the project opened again, DRC and netlist repeated | 0 records | 0 records |

DRC does not see an empty copper area, a connector that faces the wrong way or a missing paste opening. These were checked separately:

- **Copper areas:** all are filled except two small ones on the main board (one `CAM_5V`, one `3V3`); other copper connects the same pads.
- **Connectors:** the side-entry connectors open towards the board edge. The SIM holder J11 is a hinged type: its lid opens towards the board edge and the card is placed from above, so the housing must leave room above it. Its pin order and pad size match the manufacturer's drawing.
- **Solder paste:** every pad that JLCPCB assembles has a paste opening. U27 has none on purpose: the module is soldered by hand afterwards.

## High voltage

The 88 V nets have their own clearance rule: 0.275 mm between tracks and vias, 0.45 mm to copper areas. These are the values used in the design; they were not checked against a safety standard, and the board needs protection against moisture.

## Supply paths

Width of the narrowest place on the widest path, measured on the finished copper. Parallel paths are not added.

| Path | Width |
|---|---|
| Battery input to the 95 V cutoff (`BAT_F`, `VBAT_PROT`) | 1.8–3 mm |
| 12 V converter to its output capacitors | 3–4 mm |
| 12 V to the output switches U17, U18, the camera supply and D25 | 1.8 mm |
| Backup pack (`VLTO`) to the siren converter | 3 mm |
| 5 V to the lock relay and the backup pack side | 1 mm |
| `VSYS` to the LTE supply U7 | 0.8 mm |
| 3.8 V to the LTE module | 1 mm at U7, then 2.4 mm |

Directly at small chips the tracks are narrower, because the pads are (for example 0.3 mm at U7 and 0.45 mm at U33).

The supply areas are mostly on inner 3. The copper thickness of the inner layers is chosen when ordering; 1 oz is recommended for the main board. The largest voltage drop on a supply path is 128 mV with 0.5 oz and 73 mV with 1 oz (backup pack to the siren, 5.6 A); all simulations give the same result with these track resistances. The temperature must be measured on the first sample at full load.

The main board needs insulating thermal pads between its bottom side and the aluminium housing. Positions and estimated temperatures: `manufacturing/README.md` and `docs/simulation-report.html`.

## 5 V converter

The input capacitor C9 is 3.7 mm from U2 and the diode D28 is 3.5 mm from U2 (pad centre to pad centre). D28 has 58 mm² of copper on the top layer for cooling. D28 loses about 0.8 W in the worst case (calculation), so its temperature must be measured.

## USB and antenna lines

| Pair (main board) | Length of both lines |
|---|---|
| LTE service, J13 | 11.6 mm |
| Camera module service, J16 | 14.1 mm |
| Camera module to hub | 13.8 mm |
| Hub, second pair | 12.4 mm |
| Camera 1 / camera 2 | 3.1 / 11.8 mm |

Both lines of a pair have the same length to within 0.1 mm. Impedance, from an own two-dimensional calculation: 85–97 Ω for the main board pairs (target 90 Ω ± 15 %) and 50 Ω for the antenna lines. The calculation assumes 0.1 mm between the top layer and inner 1 with a dielectric constant of 4.1; on a known reference line it reads about 5 % low. With 1 oz inner copper the JLCPCB stackup `JLC061611-2116` (0.109 mm, 4.16) gives 88–101 Ω and 52 Ω. With any other stackup the values have to be calculated again. The USB lines on the handlebar board are full speed and at most 5 mm long; their impedance is not critical.

The ESD protection parts sit next to their connectors: U35 at J13 (1.9–3.2 mm), D29 at J16 (3.0–3.6 mm), D7 at J3 (2.7 mm).

## Decisions

- **NFC coil:** it is not drawn on the handlebar board. The parts and the ground layers leave no free 40 × 40 mm area, and copper under the coil would weaken it. `ANT1` is a 2-pin header for a separate coil behind the reader face of the housing. Chosen coil: TE Connectivity L000643-01 (0.9 µH, ferrite, 43.7 × 29.9 mm); mounting rules are in `manufacturing/README.md`. `ANT1` is in the parts list in `manufacturing/`.
- **Test points:** none were added. The supplies can be measured on large capacitor pads:

| Supply | Pad | Supply | Pad |
|---|---|---|---|
| `VBAT_PROT` | C1.2 | `3V3` | C58.1 |
| `VBAT_SW` | C19.1 | `3V8` | C68.1 |
| `12V` | C33.2 | `VLTO` | C42.1 |
| `5V` | C16.1 | `PVDD` | C206.1 |
| `VSYS` | C53.1 | `VHMI` | C128.1 |

- **Part names on the board:** 23 names on the main board and 6 on the handlebar board are hidden because there is no room for them. The parts are still in the project and in the placement data.

  Main board: C32, C44, C58, C120, C143, C152, C190, C203, C208, Q6, Q12, R6, R10, R12, R26, R27, R67, R137, R138, U7, U29, U33, U34. Handlebar board: C17, C18, C21, C26, R10, U1.
