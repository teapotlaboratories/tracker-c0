Teapot Laboratories · BWLC1A Rev 4 · production check

# Ready for PCBWay

The BOM and CPL were checked line by line against the board and the schematic, the two open fab issues are fixed (copper pulled back from the board edge, and U1 now gets SIMCom's stencil), three hard-to-get part lines are swapped for in-stock equivalents, and the production files are rebuilt by a script that now lives in the repo. Everything here is on branch `r4`, committed on top of `f7fa18f`.

Date **2026-11-19** · Check script **PASS** · DRC **119**, none new (copper-to-edge rule now 0.3 mm) · ERC **3 / 508**, none new · Unconnected **0** · Parity **clean**

<a id="summary"></a>

## Summary

BOM and CPL

Verified

53 lines, 112 parts, 112 placements. Every fitted part appears once, with matching part number, value, footprint, position, rotation and side.

Board edge

Fixed

Copper stays 0.3 mm from the outline on all four layers. 104 edge vias moved inward, 6 removed.

U1 stencil

Fixed

The modem's 124 pads now get SIMCom's stencil openings (A7670G guide p.23).

Stock

3 lines swapped

C30/C31 and R1/R2/R3/R7 (zero at LCSC) and Q4/Q5/Q6 (none at Digi-Key or Mouser) now use in-stock equivalents.

Still open

3 items

U1 supply, panel and fiducials, the courtyard overlaps. See the last section.

<a id="bom"></a>

## BOM and CPL verification

The check is now `hardware/tools/fab/check_production.py`. It loads the board with KiCad's Python API, exports the schematic netlist, and compares both with `TeapotlabsBWLC1A_BOM.csv`, `TeapotlabsBWLC1A_CPL.csv` and the PCBWay BOM and positions inside the Gerber zip. It exits with an error on any mismatch.

| Check | Result |  |
|---|---|---|
| Fitted parts (part number set, not DNP) vs BOM | 112 board parts, 112 in the BOM, each exactly once | pass |
| Qty column vs reference count, empty fields | 53 lines; every line has manufacturer, part number, value, footprint and a distributor number: 50 LCSC, 1 Mouser (E1), 2 Digi-Key (U3; Q4/Q5/Q6) | pass |
| BOM part number, value, footprint vs schematic and board | All agree | pass |
| CPL vs board | 112 rows; position, rotation and side match each footprint in the drill/place origin frame, the same frame as the Gerbers; all points inside the outline | pass |
| PCBWay BOM and positions (in the zip) | 53 groups; same parts, part numbers, positions and rotations as the BOM and CPL | pass |
| Zip contents | Fabrication layers only: 4 copper, paste, mask, silk, outline, PTH/NPTH drill, IPC-D-356 netlist | pass |
| Package vs part number | U6 RT9080 is TSOT-23-5 on a SOT-23-5 land: same pitch, lead span and body length (RT9080-33GJ5.pdf p.13) | ok |
| Assembly side | All 112 placements on the top. J2 on the bottom is a Tag-Connect pad pattern with no part. | ok |

### Centroids

The CPL gives each part's footprint origin. Five parts have an origin more than 0.1 mm from the centre of their pads. I compared each with its body outline: for J3 and U3 the origin is the body centre, and the pads are off-centre because they sit at one end. E1, J6 and J7 are within 0.4 mm of the body centre. No change needed; PCBWay's placement preview confirms these.

| Part | Origin to pad centre | Origin to body centre | Reading |
|---|---|---|---|
| J3 USB-C | 1.46 mm | 0.00 mm | Signal pads at the back of the receptacle |
| E1 antenna | 1.45 mm | 0.38 mm | Feed and ground pads at one end of a 38 mm part |
| U3 L96 | 0.89 mm | 0.00 mm | Uneven pad rows |
| J6, J7 u.FL | 0.29 mm | 0.36 mm | Origin on the centre pin |

<a id="stock"></a>

## Stock and part swaps

I read every LCSC product page on 2026-11-19. All 50 LCSC part numbers match their listing (manufacturer and part number). PCBWay buys from its own suppliers, so LCSC stock is a guide, but a part at zero there usually means a substitution question in the quote.

| Line | Was | Stock | Now | Stock |  |
|---|---|---|---|---|---|
| C30, C31 | Samsung CL10A105KB8NNNC, 1 µF 50 V X5R 0603 (C15849) | 0 | Samsung **CL10B105KA8NNNC**, 1 µF 25 V X7R 0603 (C29936) | 3,889,600 | swapped |
| R1, R2, R3, R7 | Uniroyal 0402WGF220JTCE, 22 Ω 1 % 0402 (C25092) | 0 | Yageo **RC0402FR-0722RL**, 22 Ω 1 % 1/16 W 0402 (C114765) | 7,880,300 | swapped |
| Q4, Q5, Q6 | Diodes DMG1012UW-7, N-FET SOT-323 (LCSC C156390) | LCSC 52<br>Digi-Key 0 | Diodes **DMN2710UW-7**, N-FET SOT-323 (Digi-Key 31-DMN2710UW-7CT-ND) | Digi-Key 1,572 | swapped |

- **C30/C31** are the input and output capacitors of the GNSS LDO (TPS7A0333). It needs at least 0.5 µF effective on the output (TPS7A0333DBVR.pdf p.5). The X7R part loses less capacitance under DC bias than the old X5R one: about −13 % at 4.2 V against −27 % (Samsung DC-bias curves). That is about 0.67 µF worst case on the input and 0.70 µF on the output.
- **R1/R2/R3/R7** are the SIM-line series resistors and the 32 kHz crystal resistor. The Yageo part has the same value, tolerance and power rating (Yageo RC0402 datasheet p.4–5), on the same 0402 land.
- Only those fields changed in the schematic (connectivity identical, ERC unchanged). In the BOM, exactly lines 11, 32 and 34 changed; the CPL is identical.

### Other lines to watch

- **U1 A7670G-LABE**: 16 at LCSC. E1 (TE 2108784-1) is sourced from Mouser and U3 (L96-M33) from Digi-Key.
- Lower but fine for small runs: C4/C21/C44 (700), D11 (1,800), U8 MCP73831 (2,890), PMV32UP (3,880).

<a id="fets"></a>

## Q4/Q5/Q6: modem control FETs

These three N-FETs drive the modem's PWRKEY and RESET (Q4, Q5) and invert its 1.8 V STATUS output (Q6). Q6 has to be fully on with only 1.8 V on its gate, and it sits with 3.3 V on its drain during sleep, so its off-state leakage counts against the one-year battery budget. LCSC had 52 of the DMG1012UW-7 (about 17 boards), Digi-Key had none, and Mouser had no listing.

Diodes' DMN2710UW-7 matches the DMG1012UW-7 on every limit in its datasheet. Its top-view drawing (p.1) has the same pin arrangement, so it drops onto the same SOT-323 land. It also costs a quarter of the LCSC price. Digi-Key is already a supplier in the BOM (for U3).

|  | DMG1012UW-7 (was) | DMN2710UW-7 (now) | DMG1012UWQ-7 (option) | WNM2021-3/TR (rejected) |
|---|---|---|---|---|
| Threshold V<sub>GS(th)</sub> | 0.5–1.0 V | 0.5–1.0 V | 0.5–1.0 V | 0.45–0.85 V |
| R<sub>DS(on)</sub> max at V<sub>GS</sub> 1.8 V | 0.75 Ω | 0.75 Ω | 0.75 Ω | 0.46 Ω |
| Off-state leakage I<sub>DSS</sub> max | 100 nA | 100 nA | 100 nA | **1 µA**: up to +1 µA of sleep current |
| Stock, 2026-11-19 | LCSC 52, Digi-Key 0 | Digi-Key 1,572 | Digi-Key 2 | LCSC 88,520 |
| Price at 100+ (USD) | 0.5564 (LCSC) | 0.1065 (Digi-Key) | 0.1555 (Digi-Key) |  |
| Source | DMG1012UW-7.pdf p.2 | DMN2710UW.pdf p.1–2 | DMG1012UWQ datasheet p.2 | WNM2021-3.pdf p.3 |

Mouser figures (3,415 DMN2710UW-7, 2,858 DMG1012UWQ-7) came through Octopart and could not be confirmed on mouser.com, and Mouser prices could not be read. Stock moves daily; re-check before the order.

<a id="edge"></a>

## Copper pulled back from the board edge

The copper-to-edge rule was 0 mm, so DRC never flagged the GND pours that ran right to the outline on all four layers, or the 110 vias whose copper sat 0.10–0.30 mm from the edge. A fab routes the outline through that copper, which exposes the inner planes at the edge, and usually puts the order on hold.

- Rule set to **0.3 mm** and every pour refilled: the GND fills now stop 0.3 mm from the outline on F.Cu, In1, In2 and B.Cu.
- **104 GND stitching vias** moved straight inward by up to 0.22 mm, so their copper is 0.32 mm from the edge. None carries a track.
- **6 vias removed**: five on the right edge between the edge and the J3 shield and J5 mounting pads, and one beside TP29. With the edge rule there is no room for them; the stitching row keeps its 1 mm pitch elsewhere.
- The LTE antenna feed and the E1 keep-out are unchanged (track geometry identical). The copper diff contains only GND vias and pours.

![Top copper at the top edge before: pour reaches the outline](../images/pcbway-readiness/edge_FCu_head.webp)

**Before** · top copper, top edge above the GNSS area: the pour reaches the outline

![Top copper at the top edge after: 0.3 mm gap](../images/pcbway-readiness/edge_FCu_now.webp)

**After** · 0.3 mm of bare laminate at the edge; the via row sits 0.12 mm further in

![Inner layer 1 before](../images/pcbway-readiness/edge_In1_head.webp)

**Before** · inner ground plane In1

![Inner layer 1 after](../images/pcbway-readiness/edge_In1_now.webp)

**After** · In1 pulled back the same way, so no plane copper is exposed by routing

![Right edge at J3 and J5 before](../images/pcbway-readiness/edge_j3_head.webp)

**Before** · right edge at J5 and J3

![Right edge at J3 and J5 after](../images/pcbway-readiness/edge_j3_now.webp)

**After** · the circled vias are removed

<a id="paste"></a>

## U1 modem stencil

U1 (SIMCom A7670G, LGA-124) had full paste on every pad. That over-pastes the twenty 2.1 mm ground pads, so the module can float, tilt or bridge. The footprint now carries SIMCom's stencil openings from the A7670G hardware design guide V1.00, Fig. 5 (p.23). Our pad geometry matches SIMCom's Fig. 4 (p.22), so the openings drop straight in.

| Pads | Pad | Stencil opening | Paste coverage |
|---|---|---|---|
| 80 edge pads | 0.6 × 2.0 mm | 0.6 × 2.5 mm obround, inner end flush, 0.5 mm past the outer end | 127 % |
| 20 inner GND pads | 2.1 × 2.1 mm | Four 0.8 mm squares, 0.15 mm inset, 0.2 mm gaps | 58 % |
| 24 small pads | 1.1 × 0.9 mm | Two 0.45 × 0.75 mm openings, 0.10 mm gap | 68 % |

The change is in the project library footprint `LGA-124_L24.0-W24.0-P1.0-A7670C-LASS` and the board copy, identically, so DRC shows no library mismatch. SIMCom specifies a **0.12–0.15 mm** stencil; choose 0.12 mm on the PCBWay order.

![U1 paste before: full pads](../images/pcbway-readiness/u1_paste_head.webp)

**Before** · top-left corner of U1, paste (amber) on every full pad

![U1 paste after: SIMCom openings](../images/pcbway-readiness/u1_paste_now.webp)

**After** · split openings on the inner and small pads; edge-pad paste runs 0.5 mm past the pad (orange)

![SIMCom A7670G recommended stencil, Fig. 5](../images/pcbway-readiness/simcom_fig5.webp)

**Source** · SIMCom A7670G hardware design guide V1.00, Fig. 5, p.23

pad (mask opening)paste on the padpaste past the pad

<a id="files"></a>

## Production files

The export pipeline now lives in the repo, so anyone can rebuild and re-check the PCBWay files:

```
hardware/tools/fab/export_production.sh   # BOM, CPL, Gerber zip, interactive BOM
python3 hardware/tools/fab/check_production.py   # PASS / FAIL before any order
```

| File | Change from `f7fa18f` |
|---|---|
| `TeapotlabsBWLC1A_BOM.csv` | Lines 11 (C30/C31), 32 (Q4/Q5/Q6) and 34 (R1/R2/R3/R7) only |
| `TeapotlabsBWLC1A_CPL.csv` | Identical |
| `TeapotlabsBWLC1A_Gerber.zip` | Copper (4 layers), F.Paste, PTH drill, IPC netlist, PCBWay BOM and positions changed; masks, silkscreens, outline, NPTH unchanged; `User_Comments.gbr` removed (it carried KiCad's stack-up table, whose core thickness disagreed with the fab notes) |
| `TeapotlabsBWLC1A_ManufacturingInfo.txt` | Board size corrected to **50.0 × 83.75 mm** (measured on the outline centreline). The file said 50.1 × 83.75; the last commit made it 83.85, which was the bounding box including the 0.1 mm outline stroke. The README had the same error and is fixed too. |
| `TeapotlabsBWLC1A_InteractiveBOM.html` | Rebuilt from the new board and BOM |

### For the PCBWay order

- PCB: upload `TeapotlabsBWLC1A_Gerber.zip`. 4 layers, 1.6 mm, 50.0 × 83.75 mm, impedance control (50 Ω coplanar feed on L1, see the manufacturing notes), tented vias.
- Assembly: top side only, 112 parts. Upload `TeapotlabsBWLC1A_BOM.csv` and `TeapotlabsBWLC1A_CPL.csv`; the zip also carries PCBWay-format copies.
- Stencil: 0.12 mm (U1 needs 0.12–0.15 mm).

<a id="open"></a>

## Still open

| Item | What | Status |
|---|---|---|
| Vias touching U1 pads | 18 vias sit within 0.15 mm of a U1 pad. Fixed the ones that mattered: the PWRKEY via moved 0.2 mm off pad 1, and pads 1, 39 and 59 lost the paste overprint that printed over vias. The 14 ground vias that overlap their own pads stay; they are tented and same-net. Details: [U1 via report](2026-11-19-u1-vias.html). | fixed |
| U1 supply | A7670G-LABE: 16 at LCSC today. Confirm PCBWay can source it, or supply it yourself. | check in quote |
| Panel and fiducials | No fiducials on the board, and J3 overhangs the right edge by 0.88 mm. PCBWay normally panelizes with rails that carry fiducials; the J3 edge needs routing, not V-scoring. You chose to leave the order notes as they are. | left as is |
| Courtyard overlaps | The 7 DRC errors are courtyard overlaps around U3 and TP29, courtyard lines only, no body overlap. | known |

Housekeeping: pushing the LFS images earlier also installed four Git LFS hooks in the local clone. Without git-lfs installed, they would have blocked every later push, so they are removed. Install git-lfs (`sudo apt install git-lfs`, then `git lfs install`) before working with the LFS files again.

---

Markdown version of [`2026-11-19-pcbway-readiness.html`](2026-11-19-pcbway-readiness.html), made with `hardware/tools/docs/html2md.py`.
