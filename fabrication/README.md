# Marathon quote package

**Hold production.** Use these files together for a quote. The board and case have not been built together. Replace the exports and drawings after any layout change.

## Check the parts before ordering

Print the [fit sheet](fit-check.pdf) on US Letter at actual size. Measure both board outlines. Each must be 160 × 75 mm. Check the [home assembly parts](../bom/README.md#parts-for-home-assembly) against the sheet and the [case model](../case/step/marathon-case.step).

- **Panel.** Match the bare 77.4 × 54 × 2.4 mm non-touch ILI9341 panel and [pin order](../documentation/PIN_MAPPING.md). Check the contact side, 0.8 mm pitch, and reach of all 18 pads with the flex folded under the right edge. Confirm with the supplier that the four LED returns can share one 30 Ω anode resistor. A panel requiring separate current limits needs a board change.
- **Controls.** Check that both membranes register on the posts with 16 mm between opposite domes. The D-pad needs room for a 5 × 0.6 mm screw head. Confirm 1 mm dome travel and diagonal movement. Verify the 0.3 mm nominal free play at the three face switches and both [shoulders](https://tech.alpsalpine.com/cms.media/product_catalog_ta_02_sksc_en_f9e52a07d5.pdf#page=2) against part and print tolerances.
- **Mute switch.** Confirm the USAKRO C698213 allows mounting by its three solder tabs alone. The design leaves both plate holes unused and 0.5 mm clearance around the plate. If the switch needs support, revise the mounting before ordering. On the first assembly, check for movement at the joints when sliding the switch.
- **Speakers.** Check both 15 mm speakers. Keep the installed depth including leads and adhesive within 4 mm. Allow a path for each pair of leads over its retaining ring.
- **Battery.** Get the protected pack drawing, ratings, and sensor curve. Allow 65 × 57 mm including protection and 11.3 mm total depth including adhesive, swelling allowance, and clearance. Check plug access and wire bends. Require at least 1 A charging, 2 A continuous discharge, and a protection trip above 3 A. Verify B1 pin 1 positive, 2 sensor, and 3 negative with a meter before connecting.
- **Temperature sensor.** Use a thermally coupled 10 kΩ sensor with the 103AT-2 curve. Including tolerance, require at least 26 kΩ at 0 °C and at most 5.2 kΩ at 45 °C. A third wire alone tells you nothing about the curve.

## Confirm with the shops

- **PCB.** Quote the [Gerber and drill archive](marathon-gerbers.zip) as a single 160 × 75 mm, two-layer, 1.0 mm FR-4 board with 1 oz copper, black mask, white legend, and ENIG gold finish. Keep the membrane contacts free of paste and markings. Confirm mask webs at the fine-pitch parts and plated routing for three 1.9 × 0.8 mm switch slots and four 1.2 × 0.6 mm shield slots.
- **Assembly.** Use the [factory parts list](../bom/board-assembly.csv), [KiCad placements](positions.csv), and [assembly drawing](assembly.pdf). There are six top and 63 bottom placements. Coordinates are in millimeters with negative Y and a common origin for both sides. Request a placement preview. Check pin 1, C22 positive, connector openings, and switch directions before approving rotations. Have the shop solder all four J4 shield legs. Leave J1, J2, J5, J6, and SW2 for home assembly.
- **Sourcing.** Confirm exact parts, stock, and any substitutions. C17, C18, C33, C34, R30, R33, and R34 need a manufacturer part number lookup. Check effective capacitance under bias for the power rails. Use BQ25616RTWR for U4. The J variant has different temperature behavior.
- **Charger pad.** Quote filling and copper capping the four 0.30 mm holes in U4's exposed pad. Confirm the five stencil windows and inspection for solder voids with the assembler. The openings clear the drills by 0.20 mm, but molten solder can still wick into an open hole.
- **Case.** Quote [seven nylon STL files](../case/stl/) in millimeters as [12 separate parts](../case/README.md#print). Confirm 1 mm walls, flatness over 165.4 mm, insert installation, USB plug access, 0.3 mm board clearance, and 0.4 mm per side for buttons and the shell joint after finishing. Cut one clear 0.5 mm [lens](../case/lens.dxf) separately. The STEP assembly includes bought parts.

## Check the first assembly

1. Inspect for shorts, especially at U4 VSET. Use a current-limited supply and a battery simulator that can absorb charge current before connecting the pack. Check nominal 4.2 V regulation and about 0.9 A charge current. Use a 5 V USB-C wall supply advertising at least 1.5 A. The board cannot detect the available current. Check input current stays below 1.5 A while playing and charging.
2. Substitute resistors between B1 pins 2 and 3. Check that 10 kΩ allows charging and that 26 kΩ, 5.2 kΩ, open, and short each stop it. Sweep from 10 kΩ in both directions. With R34 at 6.49 kΩ and R35 at 100 kΩ, both 1%, the [BQ25616 limits in section 8.5](https://www.ti.com/lit/ds/symlink/bq25616.pdf) predict cold cutoff at 20.23 to 23.29 kΩ and hot cutoff at 5.37 to 5.73 kΩ. This deliberately narrows the charging range inside 0 to 45 °C. Confirm the actual sensor tracks cell temperature.
3. Follow the [power tests](../planning/specs/011-POWER-DESIGN.md#finish-condition), including a 0.2 to 1 A load step, startup, reboot, shutdown, and low battery. Check temperatures under sustained load with the case closed. The shutdown software still needs implementation.
4. Verify Down during I²S playback with the serial port disabled for B and shutdown. Check backlight current against the panel rating at full brightness. Measure audio power into two 8 Ω dummy loads before driving the 1 W speakers at full volume. Follow the [assembly sequence](../case/README.md#hardware-and-assembly-at-home).
