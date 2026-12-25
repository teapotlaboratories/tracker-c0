Teapotlabs BWLC1A · Rev 4 · branch r4 vs f95b485 · not committed · 2026-11-17 to 2026-11-19

# BWLC1A Rev 4 Changes

Every Rev 4 change since the last commit, in one place. Part 1 replaces the modem's level shifter and adds proper RESET and STATUS drivers. Part 2 covers the BOM and parts. Part 3 is the adversarial review against the product goal (a cheap tracker that lasts a year on battery, asleep until it moves) and the fixes you chose from it.

ERC **3 errors** (pre-existing) · DRC **119** · unconnected **0** · parity **clean** · BOM **53 lines / 112 parts** · sleep **~28–41 µA** (estimate)

Part 1 · U2 · Q5 · Q6

TXB0102, RESET and STATUS

2-channel VSSOP-8 translator for the UART; open-drain RESET driver on GPIO12; STATUS inverted into GPIO17.

Part 2 · BOM

Stock, datasheets, our own iBOM

J4 swapped to an in-stock PH clone; every datasheet link a PDF; iBOM built from scratch.

Part 3 · review

Battery switch, R6, cheap wins, J4 on top

Buck replaced by a P-FET switch; GNSS reset leak removed; 45 → 29 Extended lines; single-sided assembly; corner cut-out for the cable.

<a id="tldr"></a>

## TL;DR

Eight changes since the last commit (f95b485). First the whole board, then one card per change with **before** and **after** for the schematic, the board (front copper) and a 3D render. The board now passes DRC with 119 items (none new), 0 unconnected, schematic in sync; BOM 53 lines / 112 parts, all on the top side; estimated sleep current 28–41 µA. Nothing is committed yet.

### Whole board, before and after

<a id="pane-wtop"></a>

![Top copper, after](../images/rev4-report/w_pcb_F_a7.webp)

![Top copper, before](../images/rev4-report/w_pcb_F_b.webp)

Front copper and silkscreen. Look for the modem switch (centre), the charger column and J4 at the bottom right, and the logo now at the far left.

<a id="pane-wbot"></a>

![Bottom copper, after](../images/rev4-report/w_pcb_B_a5.webp)

![Bottom copper, before](../images/rev4-report/w_pcb_B_b.webp)

Back copper and silkscreen, seen from below. J4 and its pour are gone from this side.

<a id="pane-w3t"></a>

![3D top view, after](../images/rev4-report/w3_top_a7.webp)

![3D top view, before](../images/rev4-report/w3_top_b.webp)

KiCad raytraced render, top. Parts marked DNP are still drawn by the renderer.

<a id="pane-w3b"></a>

![3D bottom view, after](../images/rev4-report/w3_bot_a5.webp)

![3D bottom view, before](../images/rev4-report/w3_bot_b.webp)

KiCad raytraced render, seen from below. The bottom side is now bare: no parts to assemble there.

<a id="pane-w3o"></a>

### 1. Modem UART shifter shrinks; RESET gets a driver

Status: done

U2 goes from the 4-channel TXB0104 (QFN-14) to the 2-channel TXB0102 (VSSOP-8), carrying only the modem UART. The freed space next to U1 pin 16 holds Q5 with R31/R32: an open-drain RESET driver on GPIO12, copied from the PWRKEY driver.

**Why:** two of the four channels were unused, and the modem RESET pin was left floating, so a hung modem could only be recovered by cutting its power.

**Schematic**

| before | after |
|---|---|
| ![TXB0104 and PWRKEY driver](../images/rev4-report/sch_before_cell.webp) | ![TXB0102 and new RESET driver Q5](../images/rev4-report/sch_after_cell_r2.webp) |

**PCB**

| before | after |
|---|---|
| ![TXB0104 west of U1](../images/rev4-report/before_u2_f.webp) | ![TXB0102, C12, C13 and Q5](../images/rev4-report/after_u2_f_r5.webp) |

**3D**

| before | after |
|---|---|
| ![render before](../images/rev4-report/before_3d_u2.webp) | ![render after](../images/rev4-report/after_3d_u2_r8.webp) |

Details: [Schematic](#schematic) · [Board: U2 and Q5](#u2) · [Routes](#routes)

### 2. Modem STATUS read through an inverter

Status: done

Q6 with R33/R34 turns the modem's 1.8 V STATUS output into a 3.3 V signal on GPIO17, inverted (low = modem on). Both STATUS routes were then tidied to 45° bends.

**Why:** a 1.8 V high is below what a 3.3 V ESP32 input reliably reads as high.

**Schematic**

| before | after |
|---|---|
| ![GPIO17 straight to STATUS](../images/rev4-report/sch_before_mc.webp) | ![Q6 inverter into GPIO17](../images/rev4-report/sch_after_mc_r2.webp) |

**PCB**

| before | after |
|---|---|
| ![empty area](../images/rev4-report/before_q6_f.webp) | ![Q6, R33, R34](../images/rev4-report/after_q6_f_r7.webp) |

**3D**

| before | after |
|---|---|
| ![render before](../images/rev4-report/before_3d_q6.webp) | ![render after](../images/rev4-report/after_3d_q6_r8.webp) |

Details: [Board: Q6](#q6) · [STATUS tidy](#status-tidy)

### 3. Modem powered straight from the battery

Status: done

The SY8089 buck (U5, L1, R16, R17, C25) is gone. Q7 (PMV32UP P-FET) switches the battery to the modem, driven by Q8 (2N7002) from CELL_EN. C44/R36 give a ~15 ms soft start (~0.24 A inrush), and R37 drains the modem rail after turn-off.

**Why:** the buck sat in dropout for most of the battery range, sagged on transmit bursts, and C25 was 47 µF where the datasheet wants 22 pF, so the modem rail took seconds to come up.

**Schematic**

| before | after |
|---|---|
| ![SY8089 buck](../images/rev4-report/fx_sw_before_sch.png) | ![Q7/Q8 battery switch](../images/rev4-report/fx_sw_after_sch_r2.png) |

**PCB**

| before | after |
|---|---|
| ![U5 and L1](../images/rev4-report/fx_sw_before_F.png) | ![Q7, Q8 and passives](../images/rev4-report/fx_sw_after_F_r2.png) |

**3D**

| before | after |
|---|---|
| ![render before](../images/rev4-report/t3_sw_b.webp) | ![render after](../images/rev4-report/t3_sw_a3.webp) |

Details: [Review fixes applied](#fixed) · [Fix before ordering](#must)

### 4. GNSS reset pull-up R6 removed

Status: done

R6 (10 k from the always-on 3.3 V to GNSS_RESET) is removed from the schematic and the board (it was first marked not fitted). Firmware drives GPIO1 open-drain, as Quectel's reference does.

**Why:** with the GNSS rail off in sleep, R6 back-fed the L96 or burned current through the GPIO: about 0.3 mA, ten times everything else asleep.

**Schematic**

| before | after |
|---|---|
| ![R6 10k](../images/rev4-report/t_sch_r6_b.png) | ![R6 DNP](../images/rev4-report/t_sch_r6_a3.png) |

**PCB**

| before | after |
|---|---|
| ![R6 area](../images/rev4-report/t_pcb_r6_b.png) | ![R6 area, unchanged copper](../images/rev4-report/t_pcb_r6_a3.png) |

R6 and its pads are gone; the green box marks where it was.

**3D**

| before | after |
|---|---|
| ![render before](../images/rev4-report/t3_r6_b.webp) | ![render after, R6 removed](../images/rev4-report/t3_r6_a3.webp) |

Red box = where R6 was.

Details: [Fix before ordering](#must) · [Firmware](#firmware)

### 5. GNSS backup always on from the battery

Status: done

The L96 backup supply (V_BCKP) is wired straight to the battery: first through JP1 with its pins swapped, then JP1 itself was removed. The backup switch (Q1, Q2, R18, R19, test point TP31) is removed with its two nets; ESP32 GPIO2 is now a no-connect.

**Why:** the backup was off unless GPIO2 held it on, so every fix was a cold start (~30 s at ~25 mA). Always-on backup costs 7 µA and gives hot starts; it also saves four parts and 7.5 µA of bias.

**Schematic**

| before | after | before | after |
|---|---|---|---|
| ![JP1 to the switch output](../images/rev4-report/t_sch_jp1_b.png) | ![V_BCKP straight to +BATT, JP1 removed](../images/rev4-report/t_sch_jp1_a4.png) | ![backup switch fitted](../images/rev4-report/t_sch_bckp_b.png) | ![backup switch removed](../images/rev4-report/t_sch_bckp_a3.png) |

**PCB**

| before | after |
|---|---|
| ![JP1 and the switch](../images/rev4-report/t_pcb_bckp_b.png) | ![JP1 removed, short +BATT link in its place](../images/rev4-report/t_pcb_bckp_a7.png) |

**3D**

| before | after |
|---|---|
| ![render before](../images/rev4-report/t3_bckp_b.webp) | ![render after, Q1/Q2/R18/R19 marked](../images/rev4-report/t3_bckp_a7.webp) |

Red boxes = where the backup-switch parts were.

Details: [Should fix](#should) · [Battery budget](#battery)

### 6. Battery connector on top, cable cut-out, logo moved

Status: done

J4 moves from the bottom to the top, so every part is on one side. The bottom-right corner is cut away (rounded corners: 1 mm, and 0.5 mm next to J4) so the cable drops past the board edge; J4 sits 3.3 mm further in. U8, C35, R23 and Q3 moved left, which widens the battery path to the modem to about 3 mm. The top logo, which sat in that corner, moved next to the GPS module, into the space freed by the backup switch and JP1 (upright, and scaled to 62% so it fits the free space, centred between U7 and the TP24 label with 1.15 mm on each side; it uses a new TeapotLogo_Small footprint in the project library). The bottom-silkscreen antenna-option note ("R25+R26 = PCB antenna / R27+R28 = u.FL") is removed, and the CHRG label is now white knockout text like the other labels.

**Why:** J4 was the only bottom-side part, which meant paying for second-side assembly and a second stencil for one connector.

**Schematic**

No schematic change: layout only (J4's part number was swapped earlier, same land pattern).

**PCB**

| before | after | before | after |
|---|---|---|---|
| ![corner, J4 on the bottom](../images/rev4-report/fx_corner_before_F.png) | ![corner, J4 on top with cut-out](../images/rev4-report/fx_corner_after4_F.png) | ![next to the GPS, before: backup switch and JP1](../images/rev4-report/t_pcb_logo_b5.png) | ![logo in the freed space](../images/rev4-report/t_pcb_logo_a7.png) |

**3D**

| before | after | before | after |
|---|---|---|---|
| ![render before](../images/rev4-report/t3_corner_b.webp) | ![render after](../images/rev4-report/t3_corner_a4.webp) | ![render before](../images/rev4-report/t3_logo_b5.webp) | ![render after](../images/rev4-report/t3_logo_a7.webp) |

Details: [Review fixes applied](#fixed) · [Cost](#cost)

### 7. Part swaps, no layout change

Status: done

| Part | Change | Why |
|---|---|---|
| Q3 | AO3407A → PMV32UP | Rated at −2.5 V gate drive; it carries the 2 A battery current (`PMV32UP.pdf` p.1–2). |
| FB2 | MMZ1608B601C → BLM18PG121SN1D | The old bead was rated 500 mA on the 500 mA charger input; the new one is 2 A, 50 mΩ. |
| 14 passives | → JLCPCB Basic parts | Each Extended part has a setup fee: Extended lines 45 → 29. |
| J4 | JST S2B-PH-SM4-TB → XYECONN XY-S2B-PH-SM4-TB | Out of stock; same land pattern. Check polarity with a real cable on board 1. |
| L1 | LVS303015 → LVS303015H, then removed | Out of stock; later removed with the buck (card 3). |

Details: [BOM and parts](#bom)

### 8. Schematic readability

Status: done

References, values, two notes and one label moved where they crowded other text or touched wires and symbol outlines: 41 field moves on 7 sheets, 2 notes nudged or reworded, 1 label one size smaller. Four local labels (RESET, PWRKEY, both CELL_STATUS_N) now sit at the end of a wire that runs under their text, like BOOT_MODE0. Nothing electrical changed: the netlist is identical, ERC unchanged, board in sync.

**Why:** several fields sat on wires or on each other (R35/C24, R29/R31, C44, Q2, R34, the USB CC resistors), and a few notes and labels overlapped.

**Power: modem switch**

| before | after |
|---|---|
| ![before](../images/rev4-report/sch_pow_sw_b.webp) | ![after](../images/rev4-report/sch_pow_sw_a.webp) |

**Power: GNSS backup switch**

| before | after |
|---|---|
| ![before](../images/rev4-report/sch_pow_q2_b.webp) | ![after](../images/rev4-report/sch_pow_q2_a.webp) |

**Cellular: RESET and PWRKEY drivers**

| before | after |
|---|---|
| ![before](../images/rev4-report/sch_cel_drv_b2.webp) | ![after](../images/rev4-report/sch_cel_drv_a2.webp) |

**Main Controller: Modem Status**

| before | after |
|---|---|
| ![before](../images/rev4-report/sch_mc_r34_b2.webp) | ![after](../images/rev4-report/sch_mc_r34_a2.webp) |

**Main Controller: GPIO17 label**

| before | after |
|---|---|
| ![before](../images/rev4-report/sch_mc_lbl_b2.webp) | ![after](../images/rev4-report/sch_mc_lbl_a2.webp) |

CELL_STATUS_N is one size smaller (the 2.54 mm pin pitch leaves no other room) and now sits at the end of its wire, text over the wire.

**USB: CC resistors**

| before | after |
|---|---|
| ![before](../images/rev4-report/sch_usb_cc_b.webp) | ![after](../images/rev4-report/sch_usb_cc_a.webp) |

Details: [Checks](#checks)

Part 1

## TXB0102, RESET and STATUS

2026-11-17. U2 shrinks from a 4-channel TXB0104 (QFN-14) to a 2-channel TXB0102 (VSSOP-8) that carries only the modem UART. The space it frees next to U1 pin 16 holds a RESET driver, Q5. STATUS reaches GPIO17 through a FET inverter, Q6, instead of feeding 1.8 V into a 3.3 V input.

<a id="drivers"></a>

## How the drivers work

Both modem pins are pulled up to VBAT by 50 kΩ inside the module, so the ESP32 must never drive them directly. Q5 copies the existing Q4 PWRKEY circuit: a 1 k series resistor, a 10 k gate pull-down that keeps the FET off while the ESP32 is in reset, and an open drain on the modem pin. Q6 turns the modem's 1.8 V STATUS output into a 3.3 V logic level with the polarity inverted.

| Fact | Value | Source |
|---|---|---|
| TXB0102 DCU pinout | 1 B2, 2 GND, 3 VCCA, 4 A2, 5 A1, 6 OE, 7 VCCB, 8 B1; matches the KiCad symbol | `TXB0102_TI.pdf` p.3, Table 4-2 |
| TXB0102 with VDD_1V8 off | "If either VCC input is at GND, all outputs are in the high-impedance state"; Ioff partial power-down | `TXB0102_TI.pdf` p.1 |
| Pull resistors on TXB I/O | Must be over 50 kΩ; none on the UART lines | `TXB0102_TI.pdf` p.3, note C |
| A7670 RESET | 50 kΩ to VBAT inside; Treset 1.5 s typical; VIL ≤ 0.5 V; open-collector reference circuit | A7670 hardware design V1.00 p.28, Table 11, Fig. 13 |
| PWRKEY and RESET together | "It is forbidden to pull down both RESET key and PWRKEY ... at the same time" | A7670 hardware design V1.00 p.26 |
| DMG1012UW at VGS 1.8 V | VGS(th) 0.5–1.0 V; RDS(on) ≤ 0.75 Ω at 1.8 V, so Q6 drain ≈ 0.25 mV at 0.33 mA | `DMG1012UW-7.pdf` p.2 |
| GPIO12, GPIO17 | Not strapping pins (strapping: GPIO0, 3, 45, 46) | `ESP32-S3_datasheet.pdf` p.32 |

<a id="schematic"></a>

## Schematic

U2 was swapped in place: the TXB0102's A1/A2/B1/B2 pins land on the existing TXD, RXD, CELL_TXD and CELL_RXD wires. The old channel 1/4 GND ties were removed; the channel 1 tie would otherwise have grounded the new OE pin. CELL_RESET was added back to the hierarchy, from GPIO12 through the root sheet to the Cellular sheet.

### Cellular sheet

*before*

![TXB0104 with channels 1 and 4 tied to GND, PWRKEY driver, old notes](../images/rev4-report/sch_before_cell.webp)

*after*

![TXB0102, new RESET driver Q5, rewritten notes](../images/rev4-report/sch_after_cell_r2.webp)

TXB0102 at U2's old position and the Q5 RESET driver, in a titled section box. The firmware notes moved to their own Modem Control box.

### U1 pin 16 and GPIO12

*before*

![U1 RESET pin with no-connect](../images/rev4-report/sch_before_u1.webp)

RESET had a no-connect flag.

*after*

![U1 RESET pin labelled RESET](../images/rev4-report/sch_after_u1_r2.webp)

RESET label, same style as the other U1 left-side labels.

### Main Controller sheet

*before*

![GPIO12 no-connect, GPIO17 to CELL_STATUS](../images/rev4-report/sch_before_mc.webp)

*after*

![GPIO12 to CELL_RESET, GPIO17 to CELL_STATUS_N, Q6 inverter](../images/rev4-report/sch_after_mc_r2.webp)

GPIO12 → CELL_RESET. GPIO17 → CELL_STATUS_N from the new Modem Status box (Q6).

### Root sheet

*before*

![Root sheet without CELL_RESET](../images/rev4-report/sch_before_root.webp)

*after*

![Root sheet with CELL_RESET pins wired](../images/rev4-report/sch_after_root_r2.webp)

CELL_RESET sheet pins on both blocks, wired.

<a id="u2"></a>

## Board: U2 and Q5

U2 sits at (128.9, 119.6) mm, rotated so its A pins face the TXD/RXD vias on the left and its B pins face the CELL_TXD/CELL_RXD vias on the right. VCCA and OE are both VDD_1V8, so one straight trace under the body links them. C12 (VCCA) and C13 (VCCB) sit next to their pins.

The DCU pin order puts CELL_TXD and CELL_RXD in opposite order to the incoming traces, so one crossing is unavoidable at any rotation. It is done with layers: the CELL_TXD via moved up its diagonal to (132.7, 118.25), and CELL_RXD passes under it on B.Cu.

Q5 is at (128.85, 116.0), with its drain about 2 mm from U1 pin 16. R31 and R32 are stacked to its left. The reference designators of U2 and the new parts are hidden on the silkscreen, like Q4, R29, R30, C11 and C12 in this area.

### Front copper

*before*

![TXB0104 QFN and its routing west of U1](../images/rev4-report/before_u2_f.webp)

*after*

![TXB0102, C12, C13 and the Q5 cluster west of U1](../images/rev4-report/after_u2_f_r5.webp)

### Back copper (seen from the top)

*before*

![Back copper before](../images/rev4-report/before_u2_b.webp)

*after*

![Back copper after](../images/rev4-report/after_u2_b_r4.webp)

TXD and RXD now end at vias beside their pads. VDD_1V8 drops from the C11/pin 15 node to a via under U2. CELL_RESET comes in at y = 112.7.

<a id="q6"></a>

## Board: Q6

Neither end of the STATUS line had room. Next to pin 66 is the antenna CPWG keep-out. Below GPIO17 the crystal traces, the USB pair and the back-side test-point fan-out fill the space. Q6 went into free front copper north of the +BATT run, at x 150–157 mm. The B.Cu STATUS line is cut there: the west part stays CELL_STATUS (gate) and the east part becomes CELL_STATUS_N (drain, to GPIO17). R34 takes 3V3 from U6 pin 5. One GND via at (157.5, 90.5) keeps the B.Cu pour filled in the pocket the cut left.

### Front copper

*before*

![Free area north of the +BATT trace](../images/rev4-report/before_q6_f.webp)

*after*

![Q6, R33, R34 placed](../images/rev4-report/after_q6_f_r7.webp)

The "CELLULAR" label moved down to clear the parts.

### Back copper (seen from the top)

*before*

![STATUS line on B.Cu before](../images/rev4-report/before_q6_b.webp)

*after*

![STATUS line split into gate and drain sides](../images/rev4-report/after_q6_b_r5.webp)

<a id="status-tidy"></a>

## STATUS routing, tidied

Cleanup on 2026-11-18, done through the KiCad MCP. Only CELL_STATUS and CELL_STATUS_N changed, and every bend on both is now 45°.

- **CELL_STATUS:** the via moved directly under the Q6 gate, so the front hop is straight instead of about 78°. On the back, the 0.45 mm stub and the 90° corner became one 45° diagonal into the existing run. At U1 pin 66 the via moved 0.03 mm so the drop is straight, with no tiny jog.
- **CELL_STATUS_N:** the via moved directly under R34 pin 2, so it drops straight from the pad with no T-junction. The back-side 90° turn became a 45° chamfer.

### Back copper, seen from the top

*before*

![Back copper: STATUS drops with a stub and 90-degree turns](../images/rev4-report/st_before_B.webp)

*after*

![Back copper: STATUS drops with 45-degree bends](../images/rev4-report/st_after_B_r3.webp)

x 134–175 mm, y 83–99 mm. Left drop: CELL_STATUS. Right drop: CELL_STATUS_N.

### Front copper at Q6

*before*

![Q6 front: angled gate hop and a T-junction down to the drain via](../images/rev4-report/st_before_Fq6.webp)

*after*

![Q6 front: straight drops under the gate pad and under R34](../images/rev4-report/st_after_Fq6_r3.webp)

Gate via under Q6 pin 1 (left). Drain via under R34 pin 2 (right).

<a id="render3d"></a>

## 3D views

KiCad raytraced renders of the last commit and of the board after this change (the whole-board view is the current board), with every module model loaded (the project's own models were Git LFS placeholders in this clone and have been fetched).

### Whole board

*before*

![Angled render of the board before the change](../images/rev4-report/before_3d_iso.webp)

now

![Angled render of the current board: modem switch, J4 on top and the corner cut-out](../images/rev4-report/now_3d_iso_r8.webp)

The current board, so it also shows the later fixes: the modem switch instead of the buck, J4 on top, and the corner cut-out.

### U2 and Q5, west of the modem

*before*

![Top render: TXB0104 QFN and Q4 above it](../images/rev4-report/before_3d_u2.webp)

*after*

![Top render: TXB0102 VSSOP, C12, C13, and the Q5 driver with R31 and R32](../images/rev4-report/after_3d_u2_r8.webp)

The VSSOP-8 takes a little less area than the QFN, and its routing is much shorter. That leaves room for Q5, R31 and R32 next to pin 16.

before · angled

![Angled close-up of U2 before](../images/rev4-report/before_3d_iso_u2.webp)

after · angled

![Angled close-up of U2 and Q5 after](../images/rev4-report/after_3d_iso_u2_r8.webp)

### Q6, north of the +BATT run

*before*

![Top render of the empty area under the CELLULAR label](../images/rev4-report/before_3d_q6.webp)

*after*

![Top render with Q6, R33, R34 and the CELLULAR label moved down](../images/rev4-report/after_3d_q6_r8.webp)

Q6 with R33 (left) and R34 (right). The "CELLULAR" label moved down below the parts.

before · angled

![Angled close-up of the Q6 area before](../images/rev4-report/before_3d_iso_q6.webp)

after · angled

![Angled close-up of the Q6 area after](../images/rev4-report/after_3d_iso_q6_r8.webp)

<a id="routes"></a>

## RESET and STATUS routes

GPIO12 is on U4's bottom row, behind two barriers: the CELL_* via column on B.Cu, and a 1 mm +BATT trace on F.Cu. CELL_RESET hops layers twice to get around them:

- B.Cu under +BATT;
- F.Cu north across the CELL_TXD/RXD lines;
- B.Cu down the free lane between the CELL_PWRKEY and CELL_TXD diagonals to Q5.

![Back copper with CELL_RESET, CELL_STATUS and CELL_STATUS_N highlighted](../images/rev4-report/route_map_r4.webp)

**CELL_RESET**CELL_STATUS (1.8 V, gate side)**CELL_STATUS_N (3.3 V, to GPIO17)solid = B.Cu, dashed = F.Cu, circle = via

Back copper, x 121–175 mm, y 80–126 mm. Green boxes: the Q5 cluster (bottom left) and the Q6 cluster (top).

Part 2

## BOM and parts

2026-11-18. Stock check, replacement parts and the interactive BOM.

<a id="bom"></a>

## BOM and parts

On 2026-11-18 every BOM line was checked against the LCSC product page and JLCPCB's parts list. JLCPCB's stock is what its assembly service uses. Three lines were out of stock. L1 and J4 got in-stock parts that fit the existing footprints (L1 was later removed with the buck, see Part 3). U1 stays the A7670G-LABE because it is the variant with the US LTE bands. Every Datasheet link now opens a PDF, and the interactive BOM is our own.

### Stock on 2026-11-18

| Line | Part | JLCPCB | LCSC | Outcome |
|---|---|---|---|---|
| U1 | A7670G-LABE, C22462360 | 0 | 0 | kept, sourcing open LCSC's third-party channel lists 2,115, delivered in 37–39 days |
| L1 | LVS303015-2R2M-N, C285837 → LVS303015H-2R2M-N, C280524 | 875 | 870 | swapped, then **removed** with the buck |
| J4 | JST S2B-PH-SM4-TB, C295747 → **XYECONN XY-S2B-PH-SM4-TB, C54582899** | 2,560 | 2,560 | swapped JST original: 13 at JLCPCB |
| Q4–Q6 | DMG1012UW-7, C156390 | 52 | – | low stock 282 in the morning, 52 by the evening of 2026-11-18. Q2 is removed now, so 3 per board: about 17 boards. Q6 needs a FET fully on at VGS 1.8 V. |
| R1–R3, R7 | 22 Ω 0402WGF220JTCE, C25092 | 4.47 M | 0 | OK at JLCPCB Basic part there; only LCSC's own store is empty |
| other 54 lines |  | at least 100 boards' worth | OK |  |

### U1: why the LABE variant

Neither A7670G variant has GNSS or Bluetooth; the board uses the L96 for GNSS. The difference is the LTE bands. Only the LABE carries B12, B13, B25 and B26, which US networks rely on. In the US the LABE runs on LTE only, because 2G GSM has been switched off there.

| Bands | A7670G-LLSE | A7670G-LABE |
|---|---|---|
| LTE-FDD B1, B2, B3, B4, B5, B7, B8, B20, B28, B66 | yes | yes |
| LTE-FDD B12, B13, B18, B19, B25, B26 | no | **yes** |
| LTE-TDD B34 | yes | no |
| LTE-TDD B38–B41, GSM 850/900/1800/1900 | yes | yes |

Source: `SIMCom_A7670X_R2_Hardware_Design_V1.09_2023-12_CN.pdf` p.12, table 4.

**Sourcing options for U1**

- LCSC's third-party channel: 2,115 A7670G-LABE, delivered in 37–39 days. JLCPCB may need the modules shipped in for assembly.
- LCSC "A7670G", C5846957: 117 in stock, but the listing names no variant. The photo shows FCC ID 2AJYU-8BAE003, which suggests the US-certified part. Use it only after LCSC confirms in writing that it ships A7670G-LABE.
- US carrier certification of the module is not checked yet.

### L1: the H version of the same inductor

Superseded: the SY8089 buck and L1 were removed on 2026-11-18 when the modem moved to a battery switch ([Review fixes applied](#fixed)). Kept here for the record.

L1 is the 2.2 µH inductor for U5, the SY8089 regulator that powers the modem from the battery. Every transmit burst passes through it. The H version is the same 3 × 3 × 1.5 mm part with a higher saturation current, and the board footprint is already the one drawn for it (`IND-SMD_L3.0-W3.0_LVS303015H-2R2M-N`).

|  | LVS303015-2R2M-N (was) | LVS303015H-2R2M-N (now) |
|---|---|---|
| Saturation current, typ (min) | 1.20 A (1.08) | **1.50 A (1.35)** |
| Heating current, typ (min) | 2.30 A (2.07) | 1.80 A (1.62) |
| DC resistance | 79 mΩ | 75 mΩ |

Source: `LVS303015-2R2M-N.pdf` (Chilisin LVS series) p.10 and p.11. The heating current is the current for a 40 °C rise. 1.8 A is still well above the modem's average draw.

### J4: battery connector, same land pattern

J4 is the LiPo connector. It was on the bottom side here; it is now on the top side, facing the corner cut-out (Part 3). Pin 1 is +LIPO, which goes to Q3; pin 2 is GND. The XYECONN part is a JST PH-compatible right-angle SMD header.

| Land pattern | J4 footprint (JST) | XYECONN drawing |
|---|---|---|
| Signal pads | 1.0 × 3.5 mm, 2.0 mm pitch | 1.0 × 3.5 mm, 2.0 mm pitch |
| Mounting pads | 1.5 × 3.4 mm at ±3.35 mm | 1.5 × 3.5 mm at ±3.35 mm |
| Gap, signal to mounting pads | 2.3 mm | 2.2 mm |

This is the battery input, so a polarity mistake goes straight onto the board. Check the first board with a real PHR-2 battery cable before building more.

### Datasheet links

53 of the 59 links used to open a web page or nothing at all. Every link was fetched and kept only if the server returned a PDF. Lines from LCSC now point at LCSC's current PDF for that exact part. The TI, Espressif, Microchip and Digikey links already worked and were kept. E1's TE link refuses scripted requests (HTTP 403), so it is unchanged and unverified.

### Interactive BOM, built from scratch

`production/TeapotlabsTrackerC0_InteractiveBOM.html` is no longer the iBOM plugin's Rev 3 output. It is built by `hardware/tools/ibom/make_ibom.py`, which reads the board with KiCad's Python module and takes its lines from the production BOM and CPL. It will not build if the BOM, the CPL and the board disagree on any part, position, side or rotation. The output is a single 1.1 MB file that works offline.

Clicking a line highlights its parts on the board, and clicking a part selects its line. Each part can be ticked off as placed. The bottom view is mirrored, the way you see it when the board is flipped. The board is drawn in KiCad's layer colours, like the images above: front copper red, back copper blue, cream silkscreen on a dark background. It shows every track, via and copper pour, and the silkscreen comes from KiCad's own plotter, so text and dashed lines look exactly as they do in KiCad. Open the live version: [BWLC1A Rev 4 Interactive BOM](../../hardware/kicad/production/TeapotlabsTrackerC0_InteractiveBOM.html).

![Interactive BOM: table on the left, board in KiCad colours on the right with C4 and C21 highlighted in green, the 100 nF line ticked off](../images/rev4-report/ibom_desk_r11.webp)

The 1 µF line is selected, and its two capacitors are highlighted on the board. The 100 nF line is ticked off as placed.

![Dark theme, both sides shown, DMG1012UW line selected with three FETs highlighted](../images/rev4-report/ibom_dark_r11.webp)

Dark theme with both sides shown. A search for "DMG" highlights Q4–Q6 (Q2 is removed now).

![Phone layout with the board above the table](../images/rev4-report/ibom_phone_r11.webp)

At phone width the board sits above the table.

Part 3

## Adversarial review and fixes

2026-11-18 to 2026-11-19. Three independent reviewers (electrical, PCB/production, fab tools) were told to break the design; findings are ranked by the product goal. First what was changed, then the original findings with their status.

<a id="fixed"></a>

## Review fixes applied

You chose items 1, 2 and 5, the cheap wins except DNP on the unused connectors, J4 on the top side, and then a cut-out for the battery cable. The fab items (copper-to-edge clearance, U1 paste) are on hold. Everything below is on branch `r4` and **not committed**. Part 3 below is the original review text: it describes the board before these fixes, with a status tag on each finding.

| Finding | What changed | Source |
|---|---|---|
| C25 47 µF on the buck FB critical | The SY8089 buck is gone (U5, L1, R16, R17, C25 removed), so C25 is moot. See the next row. | `power.kicad_sch` |
| Modem supply sag (item 5) | The modem VBAT is now switched straight from the battery: Q7 PMV32UP P-FET, driven by Q8 2N7002 from CELL_EN. R35 100 k holds Q7 off. C44 1 µF gate–drain gives a soft start (~0.27 V/ms, ~0.24 A inrush into ~870 µF). R37 1 k bleeds VBAT below 100 mV in ~3 s after turn-off. VGS(on) = −0.91 × VBAT. | `PMV32UP.pdf` p.1–2 (RDS(on) ≤ 75 mΩ at −2.5 V); `2N7002.pdf` p.2; A7670 guide p.22 Table 7 (VBAT 3.4–4.2 V) |
| R6 pulls GNSS reset to 3.3 V high | R6 is removed. Firmware must drive GPIO1 open-drain only. | `L96-M33.pdf` p.15 |
| Cheap wins | JP1 → +BATT (pins swapped, footprint rotated 180°) with the backup switch (Q1, Q2, R18, R19, TP31) removed; later JP1 itself was removed and V_BCKP goes straight to +BATT. Q3 → PMV32UP. FB2 → BLM18PG121SN1D (C14709). 14 passives moved to JLCPCB Basic parts. Extended lines 45 → 29. | JLCPCB parts API, 2026-11-18 |
| J4 on the bottom (only bottom-side part) | J4 is on the top side, so the CPL has no bottom rows. The top logo moved to the empty antenna keep-out. Battery +/− marks are on top. | `production/TeapotlabsBWLC1A_CPL.csv` |
| Battery-cable cut-out (new) | The bottom-right corner is cut away: the edge steps in 3.5 mm from y = 117 mm down to the bottom edge, with rounded corners (1 mm, and 0.5 mm next to J4), so the PH cable drops straight past the board to the battery underneath. (This replaced a closed notch, at your request.) J4 sits 3.3 mm further in. U8, C35, R23 and Q3 moved left into the old label strip, and the label moved into the +BATT pour. TP23 and TP33 moved to the bottom row. | `S2B-PH-SM4-TB_LF_SN.pdf` p.2–3 (plug 5.8 × 6.35 mm, header 6 mm deep) |

### Modem supply: buck → battery switch

*before*

![Schematic before: SY8089 buck U5 with L1, R16, R17 and C25 47 µF on the feedback node](../images/rev4-report/fx_sw_before_sch.png)

SY8089 buck, with C25 47 µF on FB.

*after*

![Schematic after: Q7 PMV32UP P-FET from +BATT to CELL_BATT, gate driven by Q8 2N7002 from CELL_EN, with R35, R36, C44 soft start and R37 bleeder](../images/rev4-report/fx_sw_after_sch_r2.png)

Q7 switches +BATT to CELL_BATT. Q8 drives it from CELL_EN, with soft start from C44/R36.

*before*

![Top copper before: U5 buck and inductor L1](../images/rev4-report/fx_sw_before_F.png)

, F.Cu: U5 and L1.

*after*

![Top copper after: Q7, Q8 and passives in the same area](../images/rev4-report/fx_sw_after_F_r2.png)

, F.Cu: Q7, Q8, R35–R37 and C44 in the same footprint area.

### Battery corner: J4 on top, cut-out, charger moved

*before*

![Top side before: charger U8, C35, Q3 next to the logo; J4 is on the bottom](../images/rev4-report/fx_corner_before_F.png)

, top: charger parts and Q3 sit by the logo, and J4 is on the bottom.

*after*

![Top side after: J4 on top, the board corner cut away in front of it down to the bottom edge, charger parts moved left into the former label strip](../images/rev4-report/fx_corner_after4_F.png)

, top: J4 faces the cut-out. Its pads are 0.30 mm from the cut edge (measured) and the body face is 0.5 mm from it.

*before*

![Bottom side before: J4 mounted on the bottom](../images/rev4-report/fx_corner_before_B.png)

, bottom: J4 was the only bottom-side part.

*after*

![Bottom side after: only two short B.Cu tracks, STAT and a +BATT link, cross the GND plane](../images/rev4-report/fx_corner_after3_B.png)

, bottom: only the STAT route and a 0.5 mm +BATT link (charge current, ≤ 500 mA) cross the GND plane.

*before*

![+BATT copper highlighted before: a 2.3 mm wide pour column feeds the strip to the modem switch](../images/rev4-report/fx_batt_before.png)

, +BATT highlighted: the battery current reached the modem through a 2.3 mm pour column.

*after*

![+BATT copper highlighted after: a wider pour lane runs from Q3's source straight up to the strip, plus a short blue B.Cu link to the charger](../images/rev4-report/fx_batt_after4.png)

: the lane runs from Q3's source straight to the strip and is about 3 mm wide. The blue line is the B.Cu link to U8 pin 3 and C35.

Crops from `kicad-cli` SVG plots of the saved, refilled boards (before = commit f95b485, after = working tree). Green boxes mark the changed areas.

### Checks

- ERC: 4 errors, all pre-existing power-pin flags (was 5; U5's is gone). DRC: 126 (was 130; 4 library warnings went with U5/L1), same types as before, 0 unconnected, schematic parity clean.
- Every layout change was first tried on a scratch copy until DRC was clean, then redone through the KiCad MCP. The real board's copper, footprints, zones, outline and texts match that copy exactly. pcbnew Python did what the MCP can't: zone outlines, the board outline, board texts and silk lines.
- Cut-out: BOM unchanged; CPL changes only C35, J4, Q3, R23, U8. Turning the notch into a cut-out changed only the outline and the pour fills: the Edge.Cuts and four copper Gerbers.
- BOM 53 lines / 112 parts. The iBOM was rebuilt and passed a browser smoke test.

Open items and firmware notes for all three parts are collected at the end: [Open items](#open), [Firmware](#firmware).

<a id="must"></a>

## Review: fix before ordering

The review as written on 2026-11-18, before any fix. Status tags: fixed on hold open kept, your call. The re-checked tag marks items I confirmed myself on the board and in the datasheet. Everything else is the reviewer's evidence, quoted with its source.

critical**C25 is 47 µF where the buck needs a 22 pF feed-forward capacitor**fixedre-checked

What

C25 connects the SY8089 FB node to CELL_BATT, in parallel with R16 (120 k). The datasheet puts Cff = 22 pF there. The part has been there since Rev 3, and both the electrical and PCB reviewers found it independently. It was most likely meant to be 47 pF.

Effect

The modem rail ramps with τ = 120 k × 47 µF ≈ 5.6 s, so it reaches 3.4 V several seconds after CELL_EN instead of in 1 ms. The ESP32 waits awake through every modem wake, and firmware that pulses PWRKEY after 500 ms would hit a half-powered modem. At turn-off, C25 drags FB below its −0.3 V absolute maximum. Loop stability is also likely to suffer (not measured).

Fix

Fit 22 pF C0G for C25. That's a value change only, on the same 0603 footprint. If more output bulk is wanted, add it from CELL_BATT to GND.

`SY8089A1AAC.pdf` p.1 Fig. 1 and p.7 Table 1 (Cff 22 pF); p.3 FB absolute max. Board: C25 pads on Net-(U5-FB) and CELL_BATT.

high**R6 pulls GNSS reset to the always-on 3.3 V**fixedre-checked

What

R6 (10 k) goes from +3V3 to GNSS_RESET (L96 pin 23, ESP32 GPIO1). The L96's own supply (GNSS_3V3) is switched off in sleep, and its regulator actively pulls that rail to ground.

Effect

Whenever GNSS is off, R6 either back-feeds the unpowered L96 through its reset pin or burns 330 µA when the GPIO is held low. The estimate is about 0.3 mA, around ten times everything else in sleep combined. The size of the leak is unmeasured. The pin is also only rated to 3.1 V high.

Fix

Don't fit R6. Drive RESET open-drain from GPIO1, as Quectel's reference does, or move the pull-up to GNSS_3V3. Also keep the L96 UART and EXTINT GPIOs low or high-Z while GNSS is off.

`L96-M33.pdf` p.15 (RESET VIHmax 3.1 V, active low), p.26 Fig. 8; `TPS7A0333DBVR.pdf` p.7 (60 Ω active pull-down when disabled).

high**Copper runs right to the board edge on all four layers**on holdre-checked

What

The copper-to-edge clearance rule is 0 mm, so DRC can never flag this. The GND pours reach the outline, and 128 vias sit 0.1–0.2 mm from the edge.

Effect

The fab will put the order on hold or pull the copper back itself. Inner-plane copper ends up exposed at the routed edge.

Fix

Set the edge clearance to 0.3 mm (0.5 mm if the panel is V-scored), refill, and move the edge via rows about 0.5 mm inward.

`bwlc1a.kicad_pro` `min_copper_edge_clearance: 0.0`; Gerber copper extent vs Edge.Cuts (PCB reviewer).

high**The modem paste stencil doesn't follow SIMCom**on hold

What

The 20 inner 2.1 mm GND pads get full-size paste, and the 80 edge pads get 2.0 × 0.6 mm openings. SIMCom specifies a 2×2 split (about 58 % coverage) on the inner pads and 0.5 × 1.5 mm on the edge pads, with a 0.12–0.15 mm stencil. Several vias also sit within 0.05 mm of U1 pads.

Effect

The modem, the most expensive part on the board, can float, tilt or bridge, which hurts yield.

Fix

Draw custom paste windows on the U1 footprint per SIMCom Fig. 5, and pull the near-pad vias at least 0.15 mm clear.

`SIMCom_A7672X_Series_Hardware_Design_V1.04_2023-02_EN.pdf` p.25 Fig. 5; F_Paste Gerber apertures (PCB reviewer).

high**The modem supply sags on transmit bursts and strands battery capacity**fixed

What

The modem needs 3.4–4.2 V with no more than 300 mV of droop. It draws about 2 A peaks on GSM and 0.5–0.64 A on LTE at full power. The buck is set to 3.87 V, so below a ~3.95 V battery it runs at 100 % duty and simply passes the battery through. The series resistance is about 0.3 Ω (buck FET, L1, FB1, Q3) plus the cell's own. L1 saturates at 1.35–1.5 A.

Effect

GSM bursts work only near full charge. On LTE the modem needs about 3.7 V or more open-circuit, so the bottom of the cell goes unused. A brownout means a reboot and a retry, which costs energy.

Fix

Firmware: lock the modem to LTE only. Hardware, your call:

- feed modem VBAT from the battery through a low-RDS(on) load switch, which is cheaper and drops less;
- or use a ≥ 2.5 A buck-boost;
- or keep the buck and fit an inductor with Isat ≥ 3 A (needs a 4 × 4 mm footprint).

A7670 hardware design V1.00 p.22–23; A7670G CN p.24, p.53; `LVS303015H-2R2M-N.pdf` p.11; `SY8089A1AAC.pdf` p.4. The droop figures are estimates.

<a id="battery"></a>

## 1-year battery budget

**After the fixes:** the R6 back-feed and the backup-switch bias are gone (struck through below). The new modem switch adds at most ~1 µA when off (`PMV32UP.pdf` p.1–2 IDSS ≤ 1 µA; `2N7002.pdf` p.2 ≤ 80 nA). Sleep floor ≈ **28–41 µA**, about 250–360 mAh a year. Datasheet typicals, not measured.

The motion wake path works: the LSM6DSO INT1 reaches ESP32 GPIO14, an RTC-capable pin that can wake the chip from deep sleep. The modem rail (CELL_EN) and the GNSS rail (GNSS_EN) switch fully off, with pull-downs. Here is what still draws current in deep sleep, from datasheet typical values:

| Item in deep sleep | Current | Source |
|---|---|---|
| ESP32-S3 deep sleep, RTC on for wake | 8 µA | ESP32-S3-MINI-1 p.30 |
| LSM6DSO accelerometer, low-power wake-up | 4.4–9.5 µA | LSM6DSO p.12 (1.6–52 Hz) |
| L96 backup (keeps hot starts) | 7 µA | L96-M33 p.11 |
| MAX17048 hibernate | 3–5 µA | MAX17048 p.2 |
| RT9080 3.3 V LDO | 2 µA | RT9080 p.1 |
| TXB0102, charger, regulators off, ESD | ≤ 4 µA | their datasheets |
| Sleep floor after the fixes | ~27–40 µA | ≈ 240–350 mAh per year |
| R6 back-feed, as built | + ~270–330 µA | estimate; measure on board 1 |
| Backup switch Q1 held on via GPIO2 (JP1 default) | + 7.5 µA | R18/R19 1 M bias |

Each motion event (a GNSS fix of about 20 s plus an LTE report of about 30 s) costs roughly 1.5 mAh. Those are assumptions, not measurements.

| Wake-ups / day | Events / year | Sleep / year | Cell needed (70 % usable) |
|---|---|---|---|
| 1 | 550 mAh | 300 mAh | ~1.2 Ah |
| 4 | 2,200 mAh | 300 mAh | ~3.6 Ah |
| 10 | 5,500 mAh | 300 mAh | ~8.3 Ah |

**Verdict.** One year is reachable at about four wake-ups a day on a 3–4 Ah LiPo. That needs three things: C25 and R6 fixed, the GNSS backup kept on so fixes are hot starts, and the modem locked to LTE. With R6 as built, the leak alone uses up about 2.6–3.2 Ah a year. The battery isn't specified anywhere yet; pick it with this table.

Electrical reviewer's budget. Event energy, cell self-discharge and usable fraction are assumptions; measure sleep and event current on the first board.

<a id="should"></a>

## Review: should fix

|  | Finding | Fix | Source |
|---|---|---|---|
| medium | fixed **GNSS backup supply is off by default.** JP1 is bridged 1–2, so V_BCKP comes through Q1, which is only on while GPIO2 is held high. Every fix becomes a cold start (≈ 30 s × 25 mA). re-checked | Bridge JP1 2–3 (backup straight from +BATT, within 1.5–4.5 V) and don't fit Q1, Q2, R18 and R19. That saves four parts and 7.5 µA. | L96-M33 p.11, p.15; board JP1 |
| medium | open **No battery under-voltage cut-off or ship mode.** U6 is always on, so a flat cell keeps feeding the ESP32 into brown-out reset loops. | At minimum, firmware uses the MAX17048 alert and goes into permanent sleep. Better: a cut-off or ship-mode switch on +BATT. | schematic topology |
| medium | fixed **Q3 (AO3407A) isn't rated at battery-level gate drive.** RDS(on) is specified only at −4.5 V and −10 V, yet it sits in the 2 A burst path. | Use PMV32UP, already in the BOM, rated at −2.5 V. Same SOT-23 pinout. | AO3407A p.1–2; PMV32UP p.1 |
| medium | fixed **FB2 is a signal bead on the 500 mA charger input.** It's rated 500 mA max with 0.4 Ω, so it eats input headroom. | Use BLM21PG300SN1D (already in the BOM) or a 0 Ω link. | MMZ1608B601C p.1; MCP73831 p.15 |
| medium | open **Vias break into small pads.** Drills sit inside or within 0.05 mm of the openings on C3, C9, C10, C32, C33, C40, U1 pin 1 and about 25 more. The fab notes say "no via-in-pad". | Pull the vias 0.1–0.15 mm clear, or pay for plugged vias. | PCB reviewer, polygon distances |
| medium | moot **The SY8089 input and ground pins connect through single thermal spokes.** The input cap C23 is 3.3 mm from the IN pin. | Solid zone connection on U5 pins 2 and 4, C23, C24, C26, C27, Q3 and J4. Move C23 next to pin 4. | SY8089A1AAC p.7 layout notes |
| medium | kept, your call **The L96 sits only ~2.9 mm from the ground edge**, where Quectel asks for ≥ 10 mm on each side, next to the LTE antenna clearance. That means longer fixes. GNSS relocation was already deferred by you; this is the specific rule it breaks. | Your decision, unchanged. Revisit if fix times are poor on the bench. | L96-M33 p.39 §4.3 |
| medium | open **Placement-file rotations are raw KiCad orientations**, with no per-package offsets. | Check every polarised part in JLCPCB's placement preview before confirming the order. | CPL vs footprints |

<a id="cost"></a>

## Review: cost

| Item | Saving | Change |
|---|---|---|
| fixed **J4 is the only bottom-side part**, so the order needs paid two-sided assembly and a second stencil for one 2-pin connector. re-checked | Second-side setup and stencil | Move J4 to the top, hand-solder it, or use a through-hole JST-PH. |
| fixed **45 of 57 LCSC lines are JLCPCB "Extended" parts**, each with a setup fee. E1 and U3 need global sourcing. | Roughly 14 fees (amount not verified) | Done: 45 → 29 Extended. Still open: merge duplicate values (the 100 nF 0603 into the 0402 line, the two 1 µF lines). |
| kept, your call **J6/J7 u.FL connectors are fitted but unused.** Their only links, R27 and R28, aren't fitted. re-checked | 2 connectors + 1 Extended line | Mark J6 and J7 DNP unless you'll use the external-antenna option. |
| fixed **GNSS backup switch** (Q1, Q2, R18, R19) | 4 parts | Remove it with the JP1 2–3 change above. |
| kept, your call **Optional parts:** J5 (Qwiic), D5/D6 LEDs, MAX17048 | Depends on use | Drop them if the product doesn't use them; a switched ADC divider can replace the fuel gauge. |

<a id="low"></a>

## Review: lower priority

- **Antenna match values:** TE measured with 12 nH / 4.7 pF, but the board has 10 nH / 3.3 pF. Our notes said those were TE's values; that's wrong. Start from 12/4.7 and tune with a VNA. re-checked (TE datasheet p.6 note 5)
- **L96 I/O at 2.8 V vs ESP32 at 3.3 V:** high levels aren't guaranteed in either direction (L96 VOH 2.4 V vs ESP32 VIH 2.475 V; ESP32 3.3 V into L96 VIHmax 3.1 V). It typically works.
- **TXB0102:** TI wants OE held low until both rails are up, and external pull-ups above 50 kΩ. Don't enable the ESP32's 45 kΩ pull-up on the RX pin.
- **Modem power-off:** firmware should wait at least 1.2 s after CELL_EN goes low before powering it back up, and always send `AT+CPOF` before cutting power.
- **Reverse-battery protection** is defeated while USB is connected (the charger lifts Q3's source).
- **Charger thermals:** U8's ground pad is on thermal relief, so charging slows when hot. Use a solid connection and 3–4 vias.
- **Fuel gauge accuracy:** the MAX17048 senses through Q3 and the shared +BATT copper. Run a dedicated trace.
- **32.768 kHz crystal:** 12 pF caps against a 12.5 pF load spec, so it runs fast. Use about 18–22 pF.
- **No fiducials, tooling or mounting holes;** several pads within 1 mm of the edge, and J3 overhangs by 0.88 mm. Needs a tab-routed panel. re-checked (no fiducials)
- **Seven parts have no courtyard** (U1, J1, J6, J7, L1, SW1, SW2), and the missing-courtyard rule is set to "ignore".
- **Fixes to the fab notes:** the outline is 50.0 × 83.75 mm, not 50.1. The stack-up should be the fab's standard stack (the CPWG still lands at 48–51 Ω). Drop `User_Comments.gbr` from the zip.
- **Labelling:** TP7 and TP8 are labelled "GPIO46" but connect to JAM_DET and GEO_FENCE; there's no VDD_1V8 test point; the FG_INT open-drain line needs the RTC pull-up enabled in sleep.

<a id="tools"></a>

## Review: fab tools

Today's outputs are correct: a fresh run reproduces the production BOM, placement file and Gerbers exactly. The gaps are in what the tools would let through on bad input.

|  | Gap | Fix |
|---|---|---|
| high | A fitted part with an empty or "-" MPN is silently dropped from the BOM and the placement file. A renamed MPN field empties the BOM with no error. | Drop only parts marked DNP; any other part without an MPN is an error. |
| high | A duplicate reference on the board doubles a placement and miscounts the PCBWay quantity. | Fail on any duplicate reference in the board or the position files. |
| high | Nothing compares the BOM's value and footprint with the board's, so a wrong part can ship. | Compare them in the iBOM cross-check and in the post-processor. |
| medium | Conflicting supplier numbers inside one BOM group get concatenated into one cell. A `kicad-cli` layer error still returns success. `rm -rf $O` is unquoted, so a path with a space deletes the wrong folders. | Validate groups, check the zip's exact file list, use `set -euo pipefail` and quoted paths. |
| medium | iBOM: "placed" marks are shared by every iBOM opened from disk. Text such as `<!--<script>` in a CSV field breaks the page. | Key storage on the board revision; escape `< > &` in the embedded data. |
| low | Keyboard selection with "Hide placed" on; Space acting on the last toolbar control; `javascript:` links not filtered; "unspecified" footprints labelled THT; a few small rounding and contrast items. | Small code fixes. |

<a id="passed"></a>

## Review: what held up

- The board's pad nets match the schematic netlist on every footprint. DRC: 130 known items, 0 unconnected, parity clean.
- Pinouts match the datasheets for every IC and FET checked: U1, U2, U4–U11, Q1–Q6.
- SY8089 output is 3.87 V (3.81–3.93 V across its reference tolerance).
- The 50 Ω antenna feed recomputes to 48–51 Ω with a field solver. The E1 keep-out matches TE's drawing, and the inner ground planes are solid.
- The PWRKEY/RESET drivers and the STATUS inverter work at these voltages. ESP32 power-up glitches can't trigger them. The UART direction through U2 is correct.
- The SIM circuit, modem VBAT decoupling and bulk capacitance match SIMCom's reference. Unused modem pins are handled per the guide.
- ESP32: EN RC, strapping pins, PSRAM pin left free and USB wiring are all correct. The IMU wake reaches an RTC GPIO.
- The modem and GNSS rails switch fully off with no leak path through the drivers.
- BOM, placement file and PCBWay files agree: 116 parts. Gerber and drill origins agree, and the layer set is complete.

<a id="plan"></a>

## Review plan, with status

Ordered by impact per effort, with what happened to each step.

1. **Value and jumper changes:** done C25 (moot, buck removed), R6 removed, V_BCKP straight to +BATT (JP1, Q1/Q2/R18/R19/TP31 removed), Q3 → PMV32UP, FB2 → BLM18PG121SN1D. kept J6/J7 fitted. open L3/C43 → 12 nH / 4.7 pF; crystal caps C20/C22 → 18–22 pF.
2. **Fab blockers:** on hold 0.3 mm copper-to-edge and the U1 paste windows (you said "not now"; both must be fixed before ordering). open vias clear of small pads.
3. **Cost:** done J4 on the top side, 14 passives to Basic (45 → 29 Extended). open merging duplicate value lines.
4. **Layout polish:** moot U5 connections (buck removed). open U8 and Q3/J4 solid connections, fuel-gauge sense trace, courtyards, fiducials.
5. **Decisions:** done modem powered by a battery switch; fuel gauge, J5 and LEDs kept. open battery size; cut-off or ship mode.
6. **Tools:** open harden `make_ibom.py` and the export script; move the export script into the repo.
7. **Firmware notes:** collected under [Firmware](#firmware).

<a id="unknown"></a>

## Review: not checked

- **Needs a board on the bench:** real sleep current (especially R6), buck stability, modem droop on bursts, antenna return loss, GNSS fix time.
- **Needs JLCPCB's tools:** per-package rotation offsets and bottom-side convention, edge and panel rules, Extended fee amounts.
- **Scanned datasheets:** pinouts of the SIM socket, USB-C, J4 clone and buttons, and J4's pin-1 polarity against a real cable.
- **Prices:** the BOM has no price column, so the cost figures are relative.

Part ·

## Checks, firmware and open items

For all three parts.

<a id="checks"></a>

## Checks

| Check | Result |  |
|---|---|---|
| **Current state (2026-11-19)** | ERC 3 errors (pre-existing power-pin flags) / 508 warnings. DRC 119 on saved fills, 0 unconnected, schematic parity clean. BOM 53 lines / 112 parts, CPL 112 rows with none on the bottom. Production files and iBOM regenerated from this board. Nothing committed. | pass |
| Review fixes (2026-11-18) | ERC 5 → 4 errors (U5's went with it); DRC 130 → 126 (4 library warnings went with U5/L1); layout prototyped on a scratch copy, replayed through the MCP, copper identical. See [Review fixes applied](#fixed). | pass |
| Cable cut-out (2026-11-19) | DRC 126 same types, 0 unconnected, parity clean; only the outline and pour fills changed; J4 pads 0.30 mm from the cut edge. BOM/CPL identical; Gerbers changed only Edge.Cuts and the four copper layers. | pass |
| Cut-out corners rounded (2026-11-19) | Inside corner 1.0 mm, top outside corner 1.0 mm, bottom outside corner 0.5 mm (1.0 mm would come within 0.20 mm of J4's mounting pad). DRC 126 same types, 0 unconnected, parity clean; only the outline and pour fills changed; J4 mounting pads 0.30 / 0.40 mm from the edge. BOM/CPL identical; Gerbers changed only Edge.Cuts and the four copper layers. | pass |
| CHRG label knockout (2026-11-19) | White background (knockout) like the other section labels, moved 0.06 mm down to centre it: 0.21 mm to D11's pads and 0.20 mm to J4's mounting pad. DRC 126 same types, 0 unconnected, parity clean; only that text changed; only the F.Silkscreen Gerber changed. | pass |
| Schematic tidy (2026-11-19) | 41 Reference/Value moves on 7 sheets through the KiCad MCP; 2 notes and 1 label by minimal text edit (no MCP tool). RESET, PWRKEY and both CELL_STATUS_N labels re-anchored at the end of a wire that runs under the text (MCP delete/add label + add wire), like BOOT_MODE0. Crowded items (under 0.6 mm to text or 0.5 mm to lines, measured from the plotted SVG) 28 → 5; the rest are a label pair at the 2.54 mm pin pitch, one note inside the ESP32 library symbol, and R21 near lines but readable. Netlist identical, ERC unchanged (4 / 517), DRC 126, 0 unconnected, parity clean. | pass |
| R6 and backup switch removed; logo rotated (2026-11-19) | R6, Q1, Q2, R18, R19 and TP31 deleted from schematic and board, with the GNSS_VBCKP and GNSS_VBCKP_EN nets (labels, sheet pins, 29 tracks/vias, the JP1-pin-3 pour); no-connects on GPIO2 and JP1 pin 3. Netlist diff exactly those parts and nets. ERC 4 errors (same) / 509 warnings; DRC 120 (6 items left with the parts), no new items, 0 unconnected, parity clean. BOM and CPL identical (the parts were already not fitted). Top logo rotated 90° CCW. | pass |
| JP1 removed; logo at 180° (2026-11-19) | JP1 deleted; the +BATT hierarchical label moved onto the V_BCKP wire, so L96 pin 8, C16 and C17 are on +BATT. Board: JP1 footprint gone, its V_BCKP tracks and vias moved to +BATT, a 0.5 mm link from the +BATT trunk to them. Netlist diff exactly that; ERC 3 errors (one power-pin error gone) / 508, no new items; DRC 119 (JP1 library warning gone), no new items, 0 unconnected, parity clean. BOM and CPL identical. Top logo turned to 180°. | pass |
| Logo moved next to the GPS; bottom antenna note removed (2026-11-19) | Top logo moved to (146.68, 80.3), into the area freed by the backup switch and JP1, still at 180°. The TP24 label moved under its pad, because it overlapped the logo. The bottom-silkscreen "ANT OPTION" note is deleted. DRC 119, no new items, 0 unconnected, parity clean. Gerber diff: only F and B silkscreen changed; BOM and CPL identical. | pass |
| Logo turned upright (2026-11-19) | Top logo rotated 180° (orientation 0) in the same spot, bbox unchanged (142.1–150.3 × 77.45–83.0). DRC 119, no new items, 0 unconnected, parity clean. Gerber diff: only F silkscreen; BOM and CPL identical. | pass |
| Logo scaled to fit (2026-11-19) | Top logo scaled to 62% (5.1 × 3.4 mm) and centred horizontally between U7 (x 141.57) and the TP24 label (x 148.97): bbox 142.73–147.82 × 79.86–83.30, 1.15 mm each side. Its right edge prints over the mask-covered +BATT trace, which is fine for silkscreen. New project footprint `bwlc1a:TeapotLogo_Small` so it matches its library entry; the bottom logo keeps `TeapotLogo`. TP24 label restored to its original place. DRC 119, no new items, 0 unconnected, parity clean. Gerber diff: only F silkscreen; BOM and CPL identical. | pass |
| ERC (TXB step) | 5 errors, unchanged (pre-existing power_pin_not_driven; U2's is now on pin 3). +4 off-grid warnings on the new root wire and RESET stub, matching the existing sheet-pin grid; +1 lib_symbol_mismatch on the new +3V3 symbol. | pass |
| DRC (TXB step) | 128 → 130. The only new items are 2 silk-on-silk overlaps where Q6's outline crosses the decorative section line at y = 86.2. No clearance, courtyard or copper errors. | cosmetic |
| Unconnected / parity | 0 unconnected; schematic parity clean. J3 shield nets restored after the sync. | pass |
| Netlist diff vs HEAD | Only: the U2 pin remap; U1.16 → RESET; U4.16 → CELL_RESET; U4.21 → CELL_STATUS_N; the new Q5, Q6, R31–R34. | pass |
| Copper diff vs HEAD | Only TXD, RXD, CELL_TXD, CELL_RXD, VDD_1V8, +3V3, GND (old U2 stubs), CELL_STATUS(_N), CELL_RESET, RESET and the Q5 gate changed. CELL_ANT, the CPWG feed and E1 are untouched. Embedded font present. | pass |
| Production | BOM 59 lines / 116 parts, CPL 116, Gerber zip with the same 17 file names. New lines: Q5/Q6 on DMG1012UW, R31 on 1k, R32/R34 on 10k, R33 100k (0402WGF1003TCE, C25741), U2 TXB0102DCUR. | done |
| STATUS tidy (2026-11-18) | Copper diff covers only CELL_STATUS and CELL_STATUS_N; pad nets identical; every bend on both nets 45°. DRC 130 unchanged, 0 unconnected, parity clean. BOM and CPL identical; Gerber copper, PTH drill and test netlist regenerated. | pass |
| BOM update (2026-11-18) | Board copper, pad nets and placement identical before and after; only J3's three shield-pad nets moved, restored to match HEAD after the sync. ERC 5 errors / 516 warnings and DRC 130 unchanged; 0 unconnected; parity clean. The BOM diff touches only L1, J4 and the Datasheet column. CPL, drill and test netlist are byte-identical, and the Gerbers differ only in their date stamps. | pass |
| LCSC stock (2026-11-17) | TXB0102DCUR C60709: 63,145. 100k C25741: 1.89 M. 1k C25543: 603 k. DMG1012UW-7 C156390: 295, 282 on 11-18 (about 70 boards; watch it). Full recheck on 11-18 under [BOM and parts](#bom). The old 10k (0402WGF1002TCE, C25744) was out of stock, so all nine 10k resistors now use FOJAN FRC0402F1002TS, C2906861 (22.5 M in stock). Only that BOM line changed. | available |
| On a real board | Not measured yet. PWRKEY, RESET and STATUS behaviour should be checked on the first Rev 4 boards. | open |

<a id="firmware"></a>

## Firmware

| Signal | Pin | Use |
|---|---|---|
| PWRKEY | `GPIO9` | Active-high. About 1 s high = on, ≥ 2.5 s = off. |
| RESET | `GPIO12` | Active-high, hold 1.5 s. Use only when the modem stops responding. Never high while GPIO9 is high. |
| STATUS | `GPIO17` | Inverted: low = modem on. External 10 k pull-up fitted, so the internal pull setting does not matter. |
| UART | `GPIO10/11` | Unchanged (CELL_TXD / CELL_RXD through U2). Don't enable the ESP32's internal pull-up on RX (TXB0102 wants > 50 kΩ). |
| Modem supply | `GPIO13` CELL_EN | High switches the battery to the modem (~15 ms soft start), then PWRKEY. Always `AT+CPOF` before CELL_EN low; wait ≥ 5 s before switching it on again (R37 bleeds VBAT below 100 mV in ~3 s). |
| GNSS reset | `GPIO1` | No pull-up any more: drive open-drain only, never push-pull high (L96 RESET VIH max 3.1 V). |
| GNSS backup | `GPIO2` | No-connect now (backup switch removed): V_BCKP is always on from +BATT directly. |
| Sleep | — | LTE only; keep the L96 UART/EXTINT pins low or high-Z while GNSS is off; enable the RTC pull-up on FG_INT in sleep; use the MAX17048 alert for a low-battery shutdown. |

<a id="open"></a>

## Open items

- **Nothing is committed.** Changed: every schematic sheet, the board, BOM/CPL/Gerber zip, the interactive BOM, plus the new `hardware/tools/ibom/` generator and the datasheet folder.
- **Sourcing:** U1 A7670G-LABE has 0 JLCPCB stock (LCSC third-party channel 37–39 days, or written confirmation that C5846957 is LABE). DMG1012UW-7 (Q4–Q6) has 52, about 17 boards; Q6 needs a part fully on at VGS 1.8 V.
- **Before ordering:** copper-to-edge clearance and the U1 paste windows (on hold); check polarised parts in JLCPCB's placement preview.
- **First board:** J4 polarity with a real PHR-2 cable; sleep current; modem-switch inrush and VBAT droop on transmit; PWRKEY, RESET and STATUS behaviour; antenna match with a VNA.
- **Undecided review items:** L3/C43 and crystal caps (value changes), duplicate BOM lines, vias in small pads, solid connections at U8/Q3/J4, fuel-gauge sense trace, cut-off/ship mode, fiducials, courtyards, tool hardening. See [Review plan](#plan).
- The README Rev 4 notes draft needs the RESET/STATUS lines and the modem switch before you approve it.
- Optional: shorten the decorative silk line at y = 86.2 to clear the two cosmetic DRC warnings.

---

Markdown version of [`2026-11-19-rev4-changes.html`](2026-11-19-rev4-changes.html), made with `hardware/tools/docs/html2md.py`. The HTML version has 1 inline diagram and interactive before/after views that are not shown here.
