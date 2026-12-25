# Task Plan: Electric cargo motorcycle control unit

## Goal
A PCBA for 48/60/72 V electric cargo motorcycles that withstands outdoor use and can be manufactured at JLCPCB. Architecture: `docs/architecture.md`.

## Next Step
Phase 4: PCB layout, starting with the open verifications in `docs/architecture.md`.

## Current Phase
Phase 4

## Phases

### Phase 1: Skill preparation and research
- [x] 5 skills selected, reviewed and installed
- [x] MCP status checked (not connected)
- [x] Architecture draft and stock check
- **Status:** complete

### Phase 2: Approval and MCP connection
- [x] Architecture approved by the user
- [x] MCP server moved to Docker, tried with a fake EasyEDA client
- [x] MCP runs on the user's computer
- **Status:** complete

### Phase 3: Schematic (EasyEDA Pro)
- [x] Power input and 95 V cutoff (EasyEDA project `devinor-main-board`, page P1)
- [x] Supplies and backup pack (pages P2–P5)
- [x] STM32, sensors, vehicle interface (pages P6–P10)
- [x] ERC warnings fixed; P1–P10 tested in simulation, the 3 design faults found were fixed (`docs/simulation-report.html`)
- [x] LTE, GNSS, camera module, audio (pages P11–P15; the 23 lines on P6 connected)
- [x] P11–P15 tested in simulation, the 3 design faults found were fixed; P1–P10 repeated with the new netlist
- [x] Retest the 5 V power margin with the LTE and handlebar currents; LM5164 replaced with LM5013 (page P2)
- [x] Handlebar board (EasyEDA project `devinor-handlebar-board`, pages H1–H4)
- [x] ERC and easyeda-schematic-review clean; missing ESD protection on the service USB lines added (`docs/schematic-review.md`)
- **Status:** complete

### Phase 4: PCB layout
- [ ] Open verifications in docs/architecture.md closed
- [x] U27 (Luckfox Core1106) footprint drawn; ERC 0 records
- [ ] 5 V converter (P2): short loop between U2, D28 and the input capacitors; large copper area for D28
- [ ] Leave a 24×24 mm opening (slot) under U27; the module has 1.3 mm tall parts on its underside
- [ ] Check the solder paste layer: many library footprints have a paste expansion of -3937 (may be without paste)
- [ ] Handlebar board: draw the NFC coil (`ANT1`, about 40 × 40 mm, 4 turns, about 1.0 µH) and keep copper away from the ESP32-C6 antenna
- [ ] Service USB protection (U35, D29 on the main board, D7 on the handlebar board) right next to its connector; USB pairs 90 Ω
- [ ] Decide on test points for the supply nets
- [ ] Placement, routing, DRC clean
- **Status:** pending

### Phase 5: Manufacturing files
- [ ] Gerber, BOM, CPL; stock refreshed (jlcpcb)
- [ ] Order only with the user's approval
- **Status:** pending

## Decisions Made
| Decision | Rationale |
|----------|-----------|
| All architecture decisions are in `docs/architecture.md` | Single source, no repetition |
| The MCP server runs in Docker, EasyEDA Pro on Windows | User decision |
| 112 calls are disabled in this version (automatic and button) | User decision |
| Bluetooth (ESP32-C6) is on the handlebar board and controls that board | User decision |
| Ready-made waterproof 3x4 membrane keypad; small display on the handlebar | User decision |
| Commit messages in English; Claude is not added as author or co-author | User decision |
| Code, comments and all file names in English; comments only where needed | User decision |
| Documents, the simulation report and the schematic texts in English | User decision |

## Errors Encountered
| Error | Resolution |
|-------|------------|
| The lcsc skill does not work on its own (missing module) | Not installed; stock was checked through the jlcsearch API |
