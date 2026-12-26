# Progress

## 2026-12-23
- 5 skills installed, MCP status and part stock checked, architecture draft written.
- Architecture and MCP approved; 112 disabled. The MCP server was tried without EasyEDA; it starts.
- Schematic drawing not started. Next step: bridge connection in a local session.
- The default branch is now `main`; all work continues on this branch. Old clones must be downloaded again.

## 2026-12-24
- MCP server moved to Docker; tried end to end on Linux. Not yet tried on Windows or with the real EasyEDA.
- GitHub operations were paused for a while at the user's request; they were reopened the same day at the user's request and the work is pushed to `main`.
- Tried on Windows: container installed, port 49620 reachable from Windows, the MCP server answers with 119 tools. This computer has no Docker Desktop; Docker runs inside WSL Ubuntu through a `docker.cmd` wrapper on the PATH.
- The bridge was verified with the real EasyEDA Pro 4.1.128: `easyeda_bridge_status` `connected: true`. After installation the extension is "Disabled"; it must be set to "Enabled" under Extensions Manager → Installed, and "Allow interactive with external" must be ticked on the Config tab. Menu: Advanced → MCP Bridge; automatic connection is on.
- Schematic: power input and 95 V cutoff drawn (33 parts, 19 nets, 72 pins). ERC 0 errors, 8 warnings; all are name labels repeated on the same wire. The nets extracted from the file on disk match the plan. Image: `docs/schematic/p01-power-input-95v.png`.
- Schematic: supplies and backup pack drawn, 4 new pages (P2 5 V, P3 12 V, P4 LTO charging, P5 power mux + 3.3 V + 3.8 V; 141 parts). The netlist produced by EasyEDA matches the hand-written list. ERC 0 errors, 9 warnings: 8 are the old name labels on P1, 1 is `PWR12_EN` waiting for the MCU. The files on disk match the live schematic. Images: `docs/schematic/p02`…`p05`.
- Schematic: STM32, sensors and vehicle interface drawn, 5 new pages (P6 STM32 and memory, P7 motion and battery temperature, P8 load measurement, P9 key and lock, P10 12 V outputs and handlebar link; 159 parts). Total 333 parts, 213 nets; the EasyEDA netlist matches the hand-written list. ERC 0 errors, 31 warnings: 23 are STM32 lines waiting for the LTE/GNSS/camera/audio pages, 8 are the old name labels on P1. The STM32 pin functions were checked against ST's pin file. The P1–P5 files did not change. Images: `docs/schematic/p06-stm32.png`, `docs/schematic/p07-motion-battery-temperature.png`, `docs/schematic/p08-load-cells.png`, `docs/schematic/p09-key-lock.png`, `docs/schematic/p10-12v-outputs-handlebar.png`.
- ERC warnings fixed: 8 wires on P1 redrawn with a single name label, 23 STM32 pins on P6 that were not used yet marked as not connected. ERC 0 errors, 0 warnings.
- P1–P10 tested with ngspice; the circuit was built from the EasyEDA netlist. 64 tests passed, 2 failed, 17 info. The power chips are behavioural models, there is no firmware and nothing was measured on a real board. Report: `docs/simulation-report.html`.
- The 3 faults found by the simulation were fixed in the schematic: C134 470 µF (P5, VSYS), D11 SMAJ100A → SMAJ90A (P9), R123 4.7 kΩ + C135 4.7 µF (P2/P3, EN_12V). Total 336 parts, 191 nets. After the fixes all tests were repeated, ERC is clean, the P2–P10 files on disk match the live schematic.
- The test scripts are in the `simulation/` folder; ngspice is in the `devinor-ngspice` container.
- Schematic: LTE, GNSS, camera module and audio drawn, 5 new pages (P11 LTE and SIM, P12 GNSS, audio codec and microphone, P13 camera module, P14 camera supply and USB, P15 amplifier and siren supply; 157 parts). The 23 lines on P6 were connected. Total 493 parts, 319 nets; the EasyEDA netlist matches the hand-written list, there are no single-ended nets. ERC: 1 record, U27 has no footprint (to be drawn in the PCB step). The P6 and P11–P15 files on disk match the live schematic; P1–P5 and P7–P10 did not change.
- Backup pack + siren + LTE simulated (`simulation/sim_siren.py`, `sim_siren2.py`); the limits are in `findings.md` and in the notes on P15. The rest of P11–P15 was not simulated.
- The footprint of the U27 camera module was drawn (112 pins, 30×30 mm, 1.00 mm pitch, 24×24 mm opening in the middle). ERC 0 records.
- P11–P15 tested in simulation; 3 design faults were found and fixed in the schematic: SIM protection D18 SMF05C → D18 + D27 USBLC6-2SC6 (P11), R160 47 Ω in parallel with the antenna supply resistor R133 (P12), siren converter C212 220 µF + R157 4.3 kΩ + C210 68 nF + C211 1 nF (P15). 39 tests passed on the new circuits, 2 info.
- The P1–P10 tests were repeated with the new netlist: 64 passed, 2 failed (limit cases known before), 17 info. Total 496 parts, 319 nets; ERC 0, the netlist matches the plan, the disk was verified. Nothing was measured on a real board.
- The work was pushed to GitHub (`main`): EasyEDA project `hardware/devinor-main-board`, page images `docs/schematic`, report `docs/simulation-report.html`.
- The simulation code, the comments and all file and folder names were translated into English; unnecessary comments were deleted. The EasyEDA project was renamed `devinor-main-board` (496 parts, 319 nets, ERC 0; same connections). The text of the documents stayed Turkish.
- All tests were repeated after the translation: 103 passed, 2 failed, 19 info; the numbers match the previous ones. The lock and camera tests used the same file name (`k_short`); this was fixed.
- The documents, the simulation report and all texts on the 15 schematic pages were translated into English. Only texts changed in the schematic: 496 parts, 319 nets, ERC 0, same connections. The outdated note on P13 about the missing U27 footprint was removed. The page images were renewed.
- Schematic: handlebar board drawn as a separate EasyEDA project, `devinor-handlebar-board` (H1 power, CAN link and SOS button; H2 ESP32-C6 controller; H3 NFC reader; H4 keypad, fingerprint, display and motion sensor). 101 parts, 72 nets; the EasyEDA netlist matches the hand-written list, there are no single-ended nets, the pin order of J1 matches J10 on the main board. ERC 0 records, the files on disk match the live schematic. The board was not simulated and nothing was measured. The main board did not change. Images: `docs/schematic/h1`…`h4`.

## 2026-12-25
- 5 V power margin tested with the LTE currents from the SIMCom hardware design guide and the calculated handlebar currents (`simulation/sim_margin.py`, 18 cases). With the LM5164 at the weak end of its tolerance and no LTO, the STM32 restarted in 3 cases.
- Schematic P2 changed: U2 LM5164 → LM5013, L1 47 µH → 33 µH (11 A), new diode D28 SS5150B, two new notes. Total 497 parts, 319 nets; the EasyEDA netlist matches the hand-written list and only U2, L1 and D28 changed. ERC 0 records, P2 on disk matches the live schematic, the other pages did not change. Image: `docs/schematic/p02-supply-5v.png`.
- All tests repeated with the new netlist: 122 passed, 1 failed (LTO at 3.4 V with 2G, known limit case), 20 info. All 18 margin cases pass. The results of the circuits that do not depend on the 5 V supply are the same as before. Nothing was measured on a real board.
- Two whole-board tests stalled in the solver with the new values; no voltage oscillated at that moment. The relative tolerance of `sim_sys.py` was raised from 0.2 % to 0.3 % and the tests now finish.
- ERC on both boards: 0 records. Rule review (`easyeda-schematic-review`, strict) on both boards; every P0, P1 and P2 record was checked against the netlist and the data sheets, and the connections of all 19 pages were read again. Results and reasons: `docs/schematic-review.md`.
- One fault found and fixed: the USB lines of the service connectors had no ESD protection. Added U35 TPD4E05U06 (P11), D29 USBLC6-2SC6 (P13) and D7 USBLC6-2SC6 (H2). Main board 499 parts, 319 nets; handlebar board 102 parts, 72 nets. Only these parts were added, no other connection changed; the files on disk match the live schematic.
- The simulations were not repeated: the added parts are not in the simulated circuits. Nothing was measured on a real board.
- PCB layout of both boards finished: main board 160 × 110 mm with 6 layers, handlebar board 78 × 54 mm with 4 layers. EasyEDA DRC (strict) 0 records on both; pads and nets match the schematic netlists (499 parts, 319 nets and 102 parts, 72 nets). The copies in `hardware/` were opened again and gave the same result. The schematic files did not change. Details and images: `docs/pcb-layout.md`.
- The routes were calculated with an own script outside EasyEDA, because the built-in autorouter left 22 DRC records on the handlebar board. The routes were then written into the project through the EasyEDA API.
- Faults found after DRC was already clean, and fixed: 28 supply copper areas were empty under the GND area; three supply paths were too narrow (0.45–0.8 mm); part names on the board overlapped.
- Nothing was manufactured or measured.
- All simulations repeated with the current netlist (499 parts): 122 passed, 1 failed (LTO at 3.4 V with 2G, known limit case), 20 info. Repeated again with the track resistance of the finished board: the same result (`PCB_R=1` in `simulation/simlib.py`). `simulation/nl.out` is now the current netlist.
- Voltage drop on the supply paths and the board temperature calculated from the finished copper. The board stays unchanged, but it needs thermal pads to the aluminium housing.
- Manufacturing files exported for both boards: `manufacturing/` (Gerber, parts list, placement, order settings, stock). The connections rebuilt from the Gerber files match the schematic of both boards. Nothing was ordered.
- NFC coil chosen: TE Connectivity L000643-01. The NXP antenna guide AN13219 could be read this time; the filter and receive values on H3 match it. New test `simulation/sim_nfc.py`: it showed that R17 and R18 (100 mW) were too weak.
- No suitable coil was found in the JLCPCB stock list, so it is bought separately. Stock and price were read from one distributor only.

## 2026-12-26

- Handlebar board: R17 and R18 changed to ERJPA3J2R2V (333 mW). All NFC checks now pass. The notes on H3 (separate coil, 4.5 V rule) and H4 (4.5 V rule) were corrected. Checked: ERC 0, DRC 0, same connections, and every copper, mask, paste and silkscreen layer identical to the last export. Only the parts list changed.
- JLCPCB quote page: both Gerber files accepted, bare boards priced. Assembly stopped at the login page. Nothing was added to a cart or ordered.
