# Tracker C0: Low-power Cellular GPS Tracker

![Tracker C0 Rev 5, 3D render with the main parts labelled: LTE antenna, GPS, LTE Cat-1 modem, ESP32-S3, USB-C, battery, motion sensor and SIM](docs/images/tracker-c0-rev5-3d-labels.webp)

Tracker C0 is a small, low-cost tracker board from Teapot Laboratories. It reports its position over LTE Cat-1 and is
meant to run for **at least a year on one battery**. To get there it spends almost all of its time in deep sleep,
wakes up when the accelerometer feels movement, takes a GNSS fix, sends a report over the cellular network, and goes
back to sleep with the modem and GNSS fully powered off.

> Formerly BWLC1A; the old GitHub URL redirects here.

| | |
|---|---|
| **Revision** | Rev 5 in progress on `main` (adds fiducials). Rev 4 (tag `rev4`) is ordered and not yet built or measured. |
| **Controller** | Espressif ESP32-S3-MINI-1-N4R2 (U4): Wi-Fi, Bluetooth LE, USB, deep sleep with RTC wake |
| **Cellular** | SIMCom A7670G-LABE (U1), LTE Cat-1, nano-SIM (J1) |
| **GNSS** | Quectel L96-M33 (U3), GPS / GLONASS / Galileo / BeiDou, built-in antenna, battery-backed hot starts |
| **Motion wake** | ST LSM6DSO 6-axis IMU (U11), INT1 to an RTC-capable ESP32 pin |
| **Battery** | Single-cell LiPo on a JST-PH 2-pin connector (J4), MAX17048 fuel gauge (U10) |
| **Charging** | USB-C (J3), MCP73831 linear charger (U8), 500 mA |
| **LTE antenna** | TE 2108784-1 PCB antenna (E1), or a u.FL connector (J6/J7) selected by resistors |
| **Expansion** | Qwiic / STEMMA QT I²C connector (J5), Tag-Connect TC2050 JTAG pads (J2), reset and boot buttons (SW1, SW2) |
| **Board** | 83.75 × 50.0 mm, 4 layers, 1.6 mm, 50 Ω coplanar antenna feed, all parts on the top side |

## Gallery

| Top | Bottom |
|---|---|
| ![3D render, top](docs/images/tracker-c0-rev5-3d-top.webp) | ![3D render, bottom](docs/images/tracker-c0-rev5-3d-bottom.webp) |
| ![Front copper and silkscreen](docs/images/tracker-c0-rev5-pcb-front.webp) | ![Back copper and silkscreen](docs/images/tracker-c0-rev5-pcb-back.webp) |

<p align="center"><img src="docs/images/tracker-c0-rev5-turntable.webp" alt="Tracker C0 Rev 5 turntable render" width="720"></p>

## Architecture

```mermaid
flowchart LR
    USB["USB-C<br/>J3"] -->|VBUS| CHG["MCP73831<br/>charger U8"]
    USB -->|"USB D+/D−"| MCU
    CHG --> BATT(("+BATT"))
    CELL["LiPo cell<br/>J4"] -->|"Q3 reverse<br/>protection"| BATT

    BATT --> LDO["RT9080 3.3 V<br/>always on"]
    LDO -->|+3V3| MCU["ESP32-S3<br/>U4"]
    LDO -->|+3V3| IMU["LSM6DSO<br/>IMU"]
    BATT --> FG["MAX17048<br/>fuel gauge"]
    BATT -->|"Q7 switch<br/>CELL_EN"| MODEM["A7670G<br/>LTE modem"]
    BATT -->|"TPS7A03 LDO<br/>GNSS_EN"| GNSS["L96-M33<br/>GNSS"]
    BATT -->|V_BCKP| GNSS

    IMU -->|"INT1 → GPIO14<br/>(wake)"| MCU
    FG -->|"ALERT → GPIO18"| MCU
    MCU <-->|"I²C (+ Qwiic J5)"| IMU
    MCU <-->|I²C| FG
    MCU <-->|"UART 3.3 V"| SHIFT["TXB0102<br/>level shifter"]
    SHIFT <-->|"UART 1.8 V"| MODEM
    MCU -->|"PWRKEY / RESET<br/>open-drain FETs"| MODEM
    MODEM -->|"STATUS → inverter"| MCU
    MCU <-->|UART| GNSS
    MODEM --- SIM["nano-SIM"]
    MODEM --- ANT["LTE antenna E1<br/>or u.FL J6/J7"]
```

### Power

Everything runs from the single-cell battery rail **+BATT**. While the tracker sleeps, only the 3.3 V regulator and
what it feeds (ESP32, IMU, the idle TXB0102 B side), the fuel gauge and the GNSS backup domain are powered.

| Rail | Source | Feeds | Switched by |
|---|---|---|---|
| +BATT | LiPo through Q3 (PMV32UP, reverse protection); charged by U8 from USB | everything below | always on |
| +3V3 | U6 RT9080-33 LDO | ESP32-S3, LSM6DSO, TXB0102 B side, Qwiic J5 | always on |
| CELL_BATT | +BATT through Q7 (PMV32UP P-FET), driven by Q8 (2N7002) | A7670G VBAT (soft start ~15 ms) | CELL_EN, GPIO13 |
| GNSS_3V3 | U7 TPS7A0333 LDO | L96-M33 VCC | GNSS_EN, GPIO4 |
| V_BCKP | +BATT directly | L96-M33 backup (keeps ephemeris for hot starts) | always on |
| VDD_1V8 | A7670G output | TXB0102 A side | on while the modem is on |

The modem draws up to about 2 A in bursts, so it takes its supply straight from the battery through a P-FET switch
rather than through a regulator.

### Operating cycle

```mermaid
stateDiagram-v2
    [*] --> DeepSleep
    DeepSleep --> Fix: IMU motion interrupt (GPIO14)<br/>or RTC timer
    Fix --> Report: GNSS_EN high, wait for a fix<br/>(hot start from V_BCKP)
    Report --> Shutdown: CELL_EN high, PWRKEY pulse,<br/>STATUS low = modem up, send report
    Shutdown --> DeepSleep: AT+CPOF, then CELL_EN low<br/>GNSS_EN low
```

### Estimated sleep budget

Datasheet typical values, **not measured yet**. Details and sources are in the
[Rev 4 change report](docs/worklog/2026-11-19-rev4-changes.md).

| In deep sleep | Current |
|---|---|
| ESP32-S3, RTC on for wake | 8 µA |
| LSM6DSO, low-power wake-up mode | 4.4 to 9.5 µA |
| L96-M33 backup domain | 7 µA |
| MAX17048, hibernate | 3 to 5 µA |
| RT9080 quiescent | 2 µA |
| TXB0102, charger, switched-off regulators, ESD | ≤ 4 µA |
| **Total** | **about 27 to 40 µA, about 240 to 350 mAh per year** |

With an assumed 1.5 mAh per wake-up (about 20 s GNSS fix plus 30 s LTE report), four wake-ups a day fit a 3 to 4 Ah
LiPo for one year. Measure sleep and event current on the first boards before choosing the cell.

## ESP32-S3 pin map

| GPIO | Net | Use |
|---|---|---|
| GPIO0 | BOOT_MODE0 | Boot strap, BOOT button SW2 |
| GPIO1 | GNSS_RESET | L96 reset, **drive open-drain only** (no pull-up) |
| GPIO4 | GNSS_EN | GNSS LDO enable |
| GPIO5 | GNSS_FO | L96 force-on |
| GPIO6 | GNSS_EXTINT | L96 external interrupt |
| GPIO7 / GPIO8 | GNSS_RXD / GNSS_TXD | GNSS UART |
| GPIO9 | CELL_PWRKEY | Modem PWRKEY through Q4, active high |
| GPIO10 / GPIO11 | CELL_TXD / CELL_RXD | Modem UART through the TXB0102 |
| GPIO12 | CELL_RESET | Modem RESET through Q5, active high |
| GPIO13 | CELL_EN | Modem battery switch Q7 |
| GPIO14 | IMU_INT | LSM6DSO INT1, deep-sleep wake source |
| GPIO17 | CELL_STATUS_N | Modem STATUS through the Q6 inverter, **low = modem on** |
| GPIO18 | FG_INT | MAX17048 ALERT |
| GPIO19 / GPIO20 | USB_D− / USB_D+ | Native USB on the USB-C connector |
| GPIO21 | GNSS_STAT | L96 status |
| GPIO36 / GPIO37 | SCL / SDA | I²C: IMU, fuel gauge, Qwiic J5 |
| GPIO39 to GPIO42 | JTAG_TCK / TDO / TDI / TMS | Tag-Connect J2 |
| GPIO47 / GPIO48 | LEDs | D6 / D5 |
| EN | CHIP_EN | Reset button SW1, Tag-Connect J2 |

### Firmware notes

- PWRKEY and RESET are pulled up to VBAT inside the modem. They are driven only through the Q4 and Q5 open-drain
  N-FETs, which are active high. Never assert both at the same time (A7670 hardware design guide).
- Before switching the modem off with CELL_EN, send `AT+CPOF`. Wait at least 5 s before switching it on again.
- GNSS_RESET has no pull-up: drive GPIO1 open-drain only.
- The modem UART is 1.8 V on the modem side. The TXB0102 translates it and goes high-impedance while the modem's
  1.8 V rail is off, so nothing back-powers the modem.

## Schematic

![Top-level schematic](docs/images/tracker-c0-rev5-schematic-root.webp)

The KiCad 10 project is in [`hardware/kicad/`](hardware/kicad): the root sheet `tracker-c0.kicad_sch` plus eight
sub-sheets (Power, Battery, USB and Charger, Main Controller, Cellular, GNSS, Sensors, Antenna), the board
`tracker-c0.kicad_pcb`, and project libraries in `library/`.

## Manufacturing

Production files are in [`hardware/kicad/production/`](hardware/kicad/production):

| File | Contents |
|---|---|
| `TeapotlabsTrackerC0_Gerber.zip` | Gerbers, PTH/NPTH drill, IPC-D-356 netlist, PCBWay BOM and positions |
| `TeapotlabsTrackerC0_BOM.csv` | Bill of materials: 53 lines, 112 parts, with LCSC, Mouser or Digi-Key part numbers |
| `TeapotlabsTrackerC0_CPL.csv` | Pick-and-place positions (top side only) |
| `TeapotlabsTrackerC0_ManufacturingInfo.txt` | Board spec, stack-up and impedance notes for the fab |
| `TeapotlabsTrackerC0_InteractiveBOM.html` | Interactive BOM for hand assembly and inspection (open in a browser) |

Board spec: 4 layers, 1.6 mm, S1000H TG150, 5/5 mil, 0.3 mm minimum hole, tented vias, red solder mask with white
silkscreen. The LTE antenna feed is a 50 Ω coplanar waveguide on L1 (0.33 mm trace, 0.2 mm gap, referenced to L2),
so order with impedance control. Copper stays 0.3 mm from the board edge. Use a 0.12 mm stencil: U1 (A7670G) carries
SIMCom's recommended stencil openings, which need 0.12 to 0.15 mm.

Rebuild and check the production files with KiCad 10 installed:

```
hardware/tools/fab/export_production.sh          # BOM, CPL, Gerber zip, interactive BOM
python3 hardware/tools/fab/check_production.py   # board, BOM, CPL and PCBWay files must agree (PASS/FAIL)
```

The production check for PCBWay (BOM and CPL verification, board-edge and stencil fixes, part swaps) is in
[`docs/worklog/2026-11-19-pcbway-readiness.md`](docs/worklog/2026-11-19-pcbway-readiness.md).

## Case and assembly

<p align="center"><a href="docs/images/case/tracker-c0-case-assembly.mp4"><img src="docs/images/case/tracker-c0-case-assembly.webp" alt="Tracker C0 case assembly: magnets, battery, board and lid, then buttons, LEDs and USB-C" width="300"></a></p>

The preview above is a small, silent copy of the assembly video. The full video (1080 × 1920, 46 s, 17 MB) is
[`docs/images/case/tracker-c0-case-assembly.mp4`](docs/images/case/tracker-c0-case-assembly.mp4): use the download
button on that page, or play it from a clone.

> **Warning:** the preview and the video show the battery wires swapped: black on the + pad, red on the − pad. Do not copy
> the wire colours. Follow the **+** mark beside J4 on the board, and check the battery leads with a meter before soldering.

The case is a two-part resin print, 88.2 × 54.4 × 14.1 mm, with the battery under the board and eight magnets hidden
in the floor so the tracker sticks to steel. Reset and boot are pressed through two springy tabs cut into the lid.
The video is a render: **the case is designed in CAD and has not been printed or fitted yet.**

This case is for a board **without J4**: the battery leads are soldered to the J4 pads. A Rev 4 or Rev 5 board with
J4 fitted does not fit, because the connector is taller than the lid allows.

### Print files

| File | What |
|---|---|
| [`hardware/case/slim_base.stl`](hardware/case/slim_base.stl) ([3MF](hardware/case/slim_base.3mf)) | Base: battery bay, board support and eight magnet pockets. 88.2 × 54.4 × 10.2 mm |
| [`hardware/case/slim_lid.stl`](hardware/case/slim_lid.stl) ([3MF](hardware/case/slim_lid.3mf)) | Lid: button tabs, LED holes, USB-C and Qwiic openings. 88.2 × 54.4 × 5.3 mm |
| [`hardware/case/tracker-c0-case-slim_assembly.step`](hardware/case/tracker-c0-case-slim_assembly.step) | Case, board and battery in place, for CAD (Git LFS) |

### Case BOM

| Item | Qty | Part | Link |
|---|---|---|---|
| Base | 1 | Resin print of `slim_base.stl` | [file](hardware/case/slim_base.stl) |
| Lid | 1 | Resin print of `slim_lid.stl` | [file](hardware/case/slim_lid.stl) |
| Resin | | Tough or ABS-like resin. The button tabs were sized with Formlabs Tough 1500 Resin V2 data | [Formlabs](https://formlabs.com/store/materials/tough-1500-resin/) |
| Battery | 1 | 405060 LiPo, 3.7 V, 4.0 × 50 × 60 mm, listed as 1500 mAh; leads soldered to the board | [AliExpress](https://www.aliexpress.com/item/1005009276730173.html), variant "405060 1500mAh" |
| Magnets | 8 | Neodymium block, 20 × 10 × 2 mm | [AliExpress](https://www.aliexpress.us/item/3256809503208522.html), variant "20x10x2mm" |
| Pad | 1 | 0.5 mm foam or Kapton, between battery and board | |
| Glue | | CA gel or epoxy, a few dots per magnet | |
| Board | 1 | Tracker C0, assembled, without J4 | [production files](hardware/kicad/production) |

The battery and magnet listings give no datasheet. The battery capacity is the seller's figure, and the magnet grade
and coating are not stated.

### Assembly

1. Glue the eight magnets into the pockets in the base, the same pole up on all eight, and let the glue cure.
2. Stick the pad on the battery and lay the battery in the bay, on top of the magnets.
3. Check the polarity with a meter, then solder the battery leads to the J4 pads (+BATT and GND).
4. Lay the board on the battery and the support block.
5. Press the lid on.

### Not verified yet

- Nothing has been printed: the lid fit, the button tabs and the connector openings are untested.
- The battery's real size and capacity, and whether its protection circuit holds during the modem's transmit bursts.
- Magnet grip through the 0.4 mm floor, and LTE antenna performance on a steel surface.

## What changed in Rev 5 (in progress)

- **Fiducials:** three global fiducials on the top side (FID1-FID3: 1 mm copper in a 2 mm mask opening) for
  pick-and-place alignment. They are board-only, so the BOM and CPL are unchanged.
- **Board colour:** the stack-up mask colour is set to red, so KiCad's 3D view matches the boards as ordered.

The Rev 4 files as ordered from PCBWay are tagged `rev4`.

## What changed in Rev 4

- **Modem UART translator:** the 4-channel TXB0104 became a 2-channel TXB0102. Modem RESET now has its own open-drain
  driver (Q5) on GPIO12.
- **Modem STATUS:** the 1.8 V STATUS output is read through a FET inverter (Q6), so GPIO17 sees a clean 3.3 V level.
- **Modem power:** the SY8089 buck is gone. The modem runs straight from the battery through a P-FET switch with a
  soft start.
- **GNSS:** the reset pull-up that back-fed current in sleep is removed. The GNSS backup supply is wired straight to
  the battery, so every fix is a hot start; the backup switch and jumper are gone.
- **Assembly:** the battery connector moved to the top, so the board is single-sided. The corner is cut away for the
  battery cable.
- **Schematic readability** and a refreshed set of production files.

The full report with before/after schematic, PCB and 3D views is
[`docs/worklog/2026-11-19-rev4-changes.md`](docs/worklog/2026-11-19-rev4-changes.md). The same report with interactive
before/after sliders is the `.html` file beside it: clone the repository and open it in a browser.

## Repository layout

```
hardware/
  kicad/          KiCad 10 project, libraries, 3D models
    production/   Gerbers, BOM, CPL, manufacturing notes, interactive BOM
  case/           Case print files (STL, 3MF) and the assembly STEP
  tools/fab/      Production export and pre-order check
  tools/ibom/     Interactive BOM generator
docs/
  images/         README images, the case assembly video and report images (Git LFS)
  worklog/        Design change reports
```

Images under `docs/images/` and the 3D models are stored with [Git LFS](https://git-lfs.com). Install it before
cloning to get the files instead of pointer stubs.

## License

[MIT](LICENSE)
