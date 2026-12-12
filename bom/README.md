# Marathon bill of materials

Quantities are for one handheld. Order a populated two-sided PCB, loose printed parts, and the items in the home assembly list. The shop fits the 69 surface-mount parts in the next three tables, six on the front and 63 on the back. Download the [factory BOM](board-assembly.csv). Use the matching [placement file](../fabrication/positions.csv) and [pre-order checklist](../fabrication/).

## Board assembly

The catalog links identify parts for the quote. PCBWay can source by manufacturer part number. Its stock, setup charges, and minimum order quantities need a quote.

| Ref | Qty | Function and footprint | Manufacturer part number | Distributor |
| --- | ---: | --- | --- | --- |
| B1 | 1 | Battery socket, right-angle JST PH, three pins, 2 mm pitch, SMT | JST S3B-PH-SM4-TB(LF)(SN) | [C265101](https://jlcpcb.com/partdetail/C265101) |
| J4 | 1 | Power-only USB-C, six surface-mount contacts and four through-hole shield legs. Include soldering all four legs in the shop quote. | GCT USB4125-GF-A-0190 | [C5246813](https://jlcpcb.com/partdetail/C5246813) |
| U2 | 1 | Stereo DAC, TSSOP-20 | TI PCM5102APWR | [C107671](https://jlcpcb.com/partdetail/C107671) |
| U3 | 1 | Stereo amplifier, narrow SOIC-16 | Slkor PAM8403 | [C5122557](https://jlcpcb.com/partdetail/C5122557) |
| U4 | 1 | Charger, RTW WQFN-24 with exposed pad | TI BQ25616RTWR | [C2866447](https://jlcpcb.com/partdetail/C2866447) |
| U5 | 1 | 5 V boost converter, SOT-563 | TI TPS61023DRLR | [C919459](https://jlcpcb.com/partdetail/C919459) |
| U6 | 1 | Power key controller, TSOT-23-8, active-high enable | Analog Devices LTC2954CTS8-1#TRPBF | [C683782](https://jlcpcb.com/partdetail/C683782) |
| U7 | 1 | Battery gauge, TDFN-8 with exposed pad | Analog Devices MAX17048G+T10 | [C2682616](https://jlcpcb.com/partdetail/C2682616) |
| Q1 | 1 | Backlight switch, SOT-23 | Alpha & Omega AO3400A | [C20917](https://jlcpcb.com/partdetail/C20917) |
| L1 | 1 | Boost, 1 µH shielded, Coilcraft XAL4020 footprint | Coilcraft XAL4020-102MEC | [C4555951](https://jlcpcb.com/partdetail/C4555951) |
| L2 | 1 | Charger, 1 µH shielded, 1008, 1.2 mm high | TDK TFM252012ALMA1R0MTAA | [C404802](https://jlcpcb.com/partdetail/C404802) |
| SW1, SW18, SW19 | 3 | Power, Start, Select. Top-push, 3.5 × 3.2 × 1.8 mm | Alps Alpine SKTHACE010 | [C341729](https://jlcpcb.com/partdetail/C341729) · [DigiKey cut tape](https://www.digikey.com/en/products/detail/alps-alpine/SKTHACE010/26519639) |
| SW20, SW21 | 2 | L and R shoulders. Side-push, 3.5 × 3.55 × 1.25 mm | Alps Alpine SKSCLDE010 | [C115362](https://jlcpcb.com/partdetail/C115362) · [DigiKey cut tape](https://www.digikey.com/en/products/detail/alps-alpine/SKSCLDE010/19529125) |

L1 needs at least 4.5 A saturation current. Coilcraft specifies 8.7 A typical at a 30% inductance drop and 14.6 mΩ maximum DC resistance for this part. TDK specifies 4.2 A minimum at a 30% drop for L2. Confirm the proposed L1 in the shop's quote. [Coilcraft](https://www.coilcraft.com/en-us/products/power/shielded-inductors/molded-inductor/xal/xal40xx/xal4020-102/) · [TDK](https://product.tdk.com/en/search/inductor/inductor/smd/info?part_no=TFM252012ALMA1R0MTAA)

### Capacitors

Package sizes are imperial. These are parts to quote for the schematic values. Before accepting the quote, check the effective capacitance at each charger and boost rail's operating voltage, including any substitutions.

| References | Qty | Value and package | Manufacturer part number | Distributor |
| --- | ---: | --- | --- | --- |
| C1, C21 | 2 | 1 µF, 25 V X7R, 0805 | Murata GRM21BR71E105KA99L | [C77080](https://jlcpcb.com/partdetail/C77080) |
| C2, C3, C4, C5, C6 | 5 | 22 µF, 25 V X5R, 0805 | Murata GRM21BR61E226ME44L | [C86816](https://jlcpcb.com/partdetail/C86816) |
| C10, C11 | 2 | 2.2 µF, 10 V X5R, 0402 | Murata GRM155R61A225KE95D | [C77002](https://jlcpcb.com/partdetail/C77002) |
| C12, C13, C23, C24, C35, C36 | 6 | 0.1 µF, 16 V X7R, 0402 | Murata GRM155R71C104KA88D | [C71629](https://jlcpcb.com/partdetail/C71629) |
| C14, C27 | 2 | 10 µF, 10 V X5R, 0603 | Murata GRM188R61A106KE69D | [C77044](https://jlcpcb.com/partdetail/C77044) |
| C15, C16 | 2 | 2.2 nF, 50 V C0G, 0603 | Murata GRM1885C1H222JA01D | [C77033](https://jlcpcb.com/partdetail/C77033) |
| C17, C18 | 2 | 0.47 µF, 16 V X7R, 0603 | Murata GRM188R71C474KA88D | [DigiKey](https://www.digikey.com/en/products/detail/murata-electronics/GRM188R71C474KA88D/702836) |
| C20, C25, C26 | 3 | 1 µF, 16 V X7R, 0603 | Murata GRM188R71C105KE15D | [C77049](https://jlcpcb.com/partdetail/C77049) |
| C22 | 1 | 220 µF, 10 V polarized polymer, 7343, 2.8 mm high | Panasonic 10TPE220ML | [C147767](https://jlcpcb.com/partdetail/C147767) |
| C28, C31 | 2 | 10 µF, 16 V X5R, 0805 | Murata GRM21BR61C106KE15L | [C77075](https://jlcpcb.com/partdetail/C77075) |
| C29 | 1 | 4.7 µF, 10 V X5R, 0603 | Murata GRM188R61A475KE15D | [C71633](https://jlcpcb.com/partdetail/C71633) |
| C30 | 1 | 47 nF, 16 V X7R, 0402 | Murata GRM155R71C473KA01D | [C77012](https://jlcpcb.com/partdetail/C77012) |
| C32 | 1 | 220 pF, 50 V C0G, 0402 | Murata GRM1555C1H221JA01D | [C71693](https://jlcpcb.com/partdetail/C71693) |
| C33 | 1 | 0.15 µF, 50 V X7R, 10%, 0603 | Murata GRM188R71H154KAC4D | [DigiKey](https://www.digikey.com/en/products/detail/murata-electronics/GRM188R71H154KAC4D/7363314) |
| C34 | 1 | 1.5 µF, 6.3 V X7R, 10%, 0603 | TDK CGA3E1X7R0J155K080AC | [DigiKey](https://www.digikey.com/en/products/detail/tdk-corporation/CGA3E1X7R0J155K080AC/3949806) |

### Resistors

The 0603 parts are 1%, 0.1 W. R30 needs at least 0.5 W for the LCD backlight. The 30 Ω part gives about 65 mA at a 5.06 V supply and a 3.1 V LED drop. Measure at full brightness on the assembled board. E-Ya specifies at most 90 mA total backlight current. [E-Ya pin table and current limit](https://www.eya-display.com/wp-content/uploads/2024/06/%E8%AF%A6%E6%83%85_07-33.jpg) · [Surenoo panel drawing](https://surenoo.tech/download/04_STP/0320/STP0320A1-240320.pdf#page=4)

| References | Qty | Value and package | Manufacturer part number | Distributor |
| --- | ---: | --- | --- | --- |
| R1, R2 | 2 | 5.1 kΩ, 0603 | Yageo RC0603FR-075K1L | [C105580](https://jlcpcb.com/partdetail/C105580) |
| R10, R11, R14, R15 | 4 | 470 Ω, 0603 | Yageo RC0603FR-07470RL | [C114669](https://jlcpcb.com/partdetail/C114669) |
| R12, R13 | 2 | 8.2 kΩ, 0603 | Yageo RC0603FR-078K2L | [C114637](https://jlcpcb.com/partdetail/C114637) |
| R20, R35, R37, R42 | 4 | 100 kΩ, 0603 | Yageo RC0603FR-07100KL | [C14675](https://jlcpcb.com/partdetail/C14675) |
| R30 | 1 | 30 Ω, 1%, 0.66 W, 1206 | Panasonic ERJ-P08F30R0V | [DigiKey](https://www.digikey.com/en/products/detail/panasonic-industry/ERJ-P08F30R0V/9812881) |
| R32 | 1 | 750 Ω, 0603 | Yageo RC0603FR-07750RL | [C114635](https://jlcpcb.com/partdetail/C114635) |
| R33 | 1 | 340 Ω, 0603 | Yageo RC0603FR-07340RL | [DigiKey](https://www.digikey.com/en/products/detail/yageo/RC0603FR-07340RL/730117) |
| R34 | 1 | 6.49 kΩ, 0603 | Yageo RC0603FR-076K49L | Quote by part number |
| R36 | 1 | 750 kΩ, 0603 | Yageo RC0603FR-07750KL | [C137684](https://jlcpcb.com/partdetail/C137684) |
| R38 | 1 | 1 MΩ, 0603 | Yageo RC0603FR-071ML | [C105578](https://jlcpcb.com/partdetail/C105578) |
| R39, R40 | 2 | 10 kΩ, 0603 | Yageo RC0603FR-0710KL | [C98220](https://jlcpcb.com/partdetail/C98220) |
| R41 | 1 | 100 Ω, 0603 | Yageo RC0603FR-07100RL | [C105588](https://jlcpcb.com/partdetail/C105588) |

R34 and R35 set the charging temperature limits for the BQ25616RTWR. Use the [sensor and bench checks](../fabrication/) before connecting a cell. The BQ25616J uses different limits.

## Parts for home assembly

Leave J1, J2, J5, J6, and SW2 unpopulated at the shop. SW10 to SW13 are exposed gold D-pad contacts. SW14 to SW17 are the ABXY contacts. The board already includes these contacts, H1 to H4 mounting holes, and TP1 to TP13 test pads. BT1 marks the cell envelope in CAD.

| Part | Buy for one handheld | Order details |
| --- | --- | --- |
| Display, J2 | 1 bare Z320IT010 | Choose **non-touch, ILI9341**, 240 × 320, four-wire SPI, 18 solder contacts on 0.8 mm pitch. Other Z320IT010 variants use an ST7789V controller or add a touch layer. Match page 4 of the Surenoo STP0320A1-240320 drawing to the seller's flex before ordering. Solder the flex at home. [Retail listing](https://www.alibaba.com/pla/Z320IT010_1600107703929.html) · [Variants](https://www.eya-display.com/z320it010/) · [Drawing](https://surenoo.tech/download/04_STP/0320/STP0320A1-240320.pdf#page=4) |
| D-pad and ABXY membranes | 2 FunnyPlaying GBC replacement silicone pad sets | Use the single four-way D-pad membrane from each set, one per cluster. The A/B and Start/Select pieces are spares. The opposing contact centers are 16 mm apart in the board design. The repair model gives a 5.5 mm center hole. Verify that the purchased membrane lies flat over the 5 mm Pi screw head and that the locating holes and button travel match. [FunnyPlaying](https://funnyplaying.com/products/gbc-replacement-silicone-pads) |
| Computer, J1 | 1 Raspberry Pi Zero 2 W, without headers | Mount on the back, component side out. [Raspberry Pi](https://www.raspberrypi.com/products/raspberry-pi-zero-2-w/) |
| Pi header | 1 Samtec TSW-120-07-T-D | Straight, tin-plated, 2 × 20, 2.54 mm pitch. Place the insulator against the back of the main board, short posts through that board, and long pins through the Pi. Trim the front ends to 0.3 mm and cover with polyimide tape. Check the fit before soldering. [Header and dimensions](https://www.digikey.com/en/products/detail/samtec-inc/TSW-120-07-T-D/1101557) |
| Pi standoffs | 4 Harwin R25-1000502 | M2.5 female-female, nickel-plated brass, 5 mm high and 5 mm across flats. Fit one between the boards at each Pi mounting hole. [Harwin](https://www.harwin.com/products/R25-1000502) |
| Pi mounting screws | 8 NBK SEC-M2.5-3-TBZ | M2.5 × 3 mm with a 5 mm diameter, 0.6 mm high head. Fit one from each end of each standoff. One front head sits below the D-pad pivot. NBK lists a 50-piece pack at $29.62. [NBK](https://www.nbk1560.com/en-US/products/specialscrew/nedzicom/lowsmallheadscrew/SEC-TBZ/SEC-M2.5-TBZ/) |
| SW2 | 1 USAKRO SS-12F15-G5 through-hole SPDT slide switch | Fit by hand. Match the 19.5 × 5.6 mm plate and three 1.5 × 0.4 mm tabs on 3 mm centers. The plate sits in the front opening. [C698213](https://www.lcsc.com/product-detail/C698213.html) · [Drawing](https://datasheet.lcsc.com/datasheet/pdf/dd919b7d3d12710c1a47e143771d2151.pdf) |
| J5, J6 | 2 prewired speakers, 8 Ω, 1 W, 15 mm diameter | Solder each speaker's pair of leads to its board pads. Limit installed depth to 4 mm including tape, terminals, and leads. Check the wire exit and grille alignment before ordering. |
| Battery | 1 protected single-cell LiPo pouch pack, 3.7 V nominal and 4.2 V fully charged with a mating three-wire PH plug | Provisional Bihuade 105063, 4,000 mAh, with the **JST PH 2.0 mm 3 Pin NTC** option. Confirm at least 1 A charging, 2 A continuous discharge, protection trip above 3 A, and a pack no larger than 57 × 65 mm including the protection board. The case allows 11.3 mm for the installed stack, including tape and clearance. Verify wire order at B1 (1 BAT+, 2 NTC, 3 GND), 10 kΩ B3435 temperature sensor, and plug clearance. Confirm the 103AT-2 resistance curve and thermal contact with the cell. The 3,500 mAh 105060 fallback needs the same checks and gives less runtime. [105063](https://bihuade.com/products/37v-105063-4000mah) · [Battery fit and acceptance checks](../planning/specs/022-BATTERY-SPACE.md) |
| Case and buttons | 12 loose prints from 7 STL files | Order 1 front shell, 1 back shell, 1 D-pad, 4 ABXY caps, 2 Start/Select caps, 1 power cap, and 2 shoulders. Quote the print process, wall thickness, and shell and button clearance with the shop before ordering. [Print files and assembly](../case/) |
| Case hardware | 4 M2 × 12 mm DIN 912 socket-head screws and 4 CNC Kitchen M2 × 3 mm heat-set inserts | The inserts measure 3.6 mm across the knurls and take a 3.2 mm bore. Agree on the installation method for the shop's print material. CNC Kitchen sells 100 inserts per pack. [Inserts](https://cnckitchen.store/products/heat-set-insert-m2-x-3-100-pieces) · [Bore drawing](https://cnckitchen.com/s/CNCKitchen_Heat-Set-Insert-Dimensions-and-Design-Guidelines.pdf#page=2) |
| Display lens | 1 laser-cut, 0.5 mm clear acrylic or polycarbonate | Cut 71.2 × 55.0 mm with 1.7 mm corner radii. Use the cutter drawing from the same revision as the front shell. [Lens cutting file](../case/lens.dxf) |
| LCD shims | 4 rigid insulating strips | Cut four 8 × 2.5 mm supports from insulating polystyrene sheet. With the panel's 0.15 mm back tape under each support, use nominal 0.75 mm sheet and 0.10 mm mounting tape for a 1.0 mm installed stack. If the tape layout differs, adjust the shim stack to keep the same height. [Evergreen 9030 sheet](https://evergreenscalemodels.com/products/9030-030-75mm-plain-opaque-white-polystyrene-sheet) |
| Adhesives | 1 set | Closed-cell foam gasket sized to the assembled gap (0.6 mm compressed in CAD), thin lens tape, polyimide tape for the header, adhesive for each speaker, and a cell mounting pad. Measure the LCD stack before cutting the gasket. |
| Storage | 1 microSD card | Class 10, 32 GB or larger. Install the Pi software before closing the case. [Software status](../software/) |

## Cost and purchasing

The bare screen lists at $5.30 to $6.30 with a one-piece minimum. Two sets of membranes at $1.90 each cost $3.80. The two purchases together are **$9.10 to $10.10 before tax and shipping**. The battery listing shows about $9.90, pending confirmation of the three-wire variant. [Display](https://www.alibaba.com/pla/Z320IT010_1600107703929.html) · [Membranes](https://funnyplaying.com/products/gbc-replacement-silicone-pads) · [Cell](https://bihuade.com/products/37v-105063-4000mah)

For a whole-handheld price, add the populated board, outsourced prints, lens, Pi, mounting hardware, storage, and any remaining loose parts. Use a shop quote for the board and prints. Include assembly setup, minimum quantities, tax, and shipping before comparing totals.

## Breadboard prototype

The prototype uses an IP5306 breakout with a 500 mAh cell and a 14-pin ILI9341 display breakout. The speakers and buttons were tested on the breadboard with separate DAC and amplifier modules. [Wiring and test results](../documentation/PROTOTYPE_BUILD_GUIDE.md)

### Prototype Order (2026-03-22)

| Item | Source | Cost |
|------|--------|------|
| IP5306 breakout (10-pack) | Amazon | $10.00 |
| LiPo battery 500mAh | Amazon | $7.09 |
| PCM5102A DAC breakout (x2) | AliExpress | ~$2.00 |
| PAM8403 amp breakout (5-pack) | AliExpress | ~$3.55 |
| ILI9341 3.2" SPI display | AliExpress | $7.60 |
| Speakers 15mm (pair) | AliExpress | $2.87 |
| **Prototype total** | | **~$33** |

Amazon order: ~$17 | AliExpress order: ~$19 (may be split across multiple carts due to AE's Dollar Express vs regular marketplace).

## Decision Log

These entries record earlier revisions. The two-pin C295747 battery connector and the 22 Ω backlight resistor below were replaced. Order the three-pin C265101 and the 30 Ω resistor listed above.

| Date | Decision | Rationale |
|------|----------|-----------|
| 2026-03-03 | IP5306 for power management | Handles charging + boost + load sharing in one chip. Cheap breakout boards available for prototyping. Same chip integrates onto final PCB. |
| 2026-03-03 | Prototype with breadboard + IP5306 boards | Tactile learning experience, no bench supply needed, cheap to iterate. |
| 2026-03-03 | JLCPCB/PCBWay for final assembly | They can solder SMD components (IP5306, passives) onto the custom PCB. |
| 2026-03-03 | Integrate ALL breakout boards as bare chips on final PCB | By integrating IP5306 + PAM8403 + PCM5102A as bare ICs directly on the PCB instead of using breakout boards, we reclaim ~15-20cm² of space for a larger battery. Prototype with breakout boards, final build uses integrated chips. |
| 2026-03-03 | Battery: maximize area, keep thin (≤6mm) | No extra width available in case. Instead of going thicker, reclaim board space and use a wider/longer thin cell. Minimum target 2000mAh, stretch 3000mAh. Final size TBD after PCB layout. |
| 2026-03-03 | Ditch headphone jack, keep speakers + mute switch | No 3.5mm devices owned. Bluetooth available via Pi Zero 2W for private listening (with latency tradeoff). Speakers for gameplay audio. Mute switch for quick silence. Software volume via RetroPie for fine control. Saves board space and simplifies audio circuit. |
| 2026-03-05 | ILI9341 display: bare 18-pin FPC screen + adapter board | Same listing for both prototype and final build. Adapter board breaks 18-pin FPC to 14-pin header for breadboard use (with F-M jumper wires). Bare screen ribbon solders to final PCB. [AliExpress](https://www.aliexpress.com/item/1005003005329598.html). Buy 1x with adapter + 1x bare. ~$7 each. |
| 2026-03-05 | Speakers: 8 ohm, 1W, ~10-15mm pre-wired | Commodity part, not mission-critical. Any 8 ohm small speaker works with PAM8403. Exact size to be matched to case cutouts later. ~$2 for a pair. |
| 2026-03-05 | Silicone membrane pads for D-pad + ABXY | Two identical cross-shaped pads for D-pad and ABXY. Plan: buy pads first, design PCB contact spacing to match. Still researching exact source. Options include generic cross pads or repurposed console pads (GBC, SNES, DS). |
| 2026-03-22 | Prototype order placed (Amazon + AliExpress) | All prototype components ordered. Amazon: IP5306 boards (10-pack) + 500mAh LiPo. AliExpress: PCM5102A (x2), PAM8403 (5-pack), ILI9341 3.2" display, speakers. Total ~$36. |
| 2026-03-22 | Prototype display: all-in-one module (not bare FPC + adapter) | Found an ILI9341 3.2" SPI module with screen and pins on a single rigid board that plugs directly into a breadboard. Easier for prototyping than the bare FPC + adapter approach. Bare FPC screen still planned for final PCB. |
| 2026-04-03 | Breadboard prototype: all subsystems verified | Power (IP5306, 5.1V output, play-while-charging), display (ILI9341 via SPI/fbcp-ili9341), audio (PCM5102A DAC + PAM8403 amp, I2S via hifiberry-dac overlay), buttons (mk_arcade_joystick_rpi kernel module). Full prototype build guide in documentation/PROTOTYPE_BUILD_GUIDE.md. |
| 2026-04-04 | Button driver: mk_arcade_joystick_rpi, NOT retrogame | Retrogame creates a virtual keyboard device that EmulationStation (on this Buster image) does not recognize. mk_arcade_joystick_rpi creates a proper joystick device that ES natively supports. Config: map=5 with custom GPIO list. |
| 2026-04-21 | Pi Zero 2 W (no headers) for final build | Final PCB solders the Pi direct. WH variant is fine for prototyping but headers have to be desoldered before the final build. Plain W is cheaper and saves the desolder step for anyone replicating this. |
| 2026-04-21 | Case: custom 3D-printed design | Earlier plan was to base the case on existing Thingiverse STLs. Decision changed to designing the case from scratch to fit the custom PCB footprint, battery, and component layout exactly. STL files will be published in this repo when the design is complete. |
| 2026-09-21 | Locked final-PCB parts | IP5306 (LCSC C181692), PCM5102APWR (C107671), Slkor PAM8403 (C5122557) because the Diodes Inc. part is NRND/EOL, GCT USB4125 power-only USB-C (C5246813), JST-PH battery connector (C295747), Alps SKTHACE010 / SKSCLDE010 switches. |
| 2026-09-21 | Backlight from 5V through 22 ohm | The bare panel has no current limiting. 3.3V leaves only 0.2V of headroom over the ~3.1V backlight, so the current would swing with LED tolerance. 5V through 22 ohm gives about 86 mA. |
| 2026-09-21 | Landscape layout, 160 x 75 mm | Screen centered, D-pad left, ABXY right, shoulders on the top edge. The 77.4 x 54 mm LCD body sets the minimum size. |
| 2026-09-22 | Pi mounts on standoffs with long-tail header pins | Pi on the back of the board, component side out, 5 mm M2.5 standoffs, 2x20 long-tail pins soldered through both boards. Replaces the earlier plan of soldering the Pi flat to pads. |
| 2026-09-22 | 1.0 mm board, ENIG finish | Thin handheld target. ENIG because the membrane buttons press directly on exposed copper contacts. |
| 2026-11-02 | Replace the IP5306 with a BQ25616 charger, TPS61023 boost, LTC2954 power key controller and MAX17048 gauge | Thin cells allow about 1 A of charge, not the IP5306's fixed 2.1 A, and charging needs a temperature cutoff. The power key now shuts Linux down cleanly, the board powers off after a halt, and the Pi can read the battery level. Battery space grows to 63 x 50 mm for a 505060 cell with its protection board. Spec: `planning/specs/011-POWER-DESIGN.md`. |
| 2026-11-07 | Battery space grows to 67 x 59 mm, for a 105060-class cell of about 4000 mAh, about 10 mm thick | No in-stock cell that fit 63 x 50 x 6 mm held more than about 2000 mAh, about 2 hours of heavy play. The case gets about 1.3 mm deeper than the Pi needs. B1 turns to open toward the top edge, clear of the cell. Spec: `planning/specs/022-BATTERY-SPACE.md`. |
| 2026-11-08 | Case: first concept in CadQuery, two shells held by M2 screws into heat-set inserts | The case is code, so each change reads as a diff; the STEP file still opens in FreeCAD. The case prints at home without supports, black with red caps. Spec: `planning/specs/027-CASE-CONCEPT.md`. |
| 2026-11-08 | Case slimmed from 20.4 to 18.5 mm: header pins trimmed under the LCD, a 0.5 mm lens, a 1.2 mm floor, M2 x 12 mm screws | Thinner without shaping the back or shrinking the battery space. The 20.4 mm design is tagged `case-concept-1`. Spec 027, "Slimming". |
