# Case

The 3D-printed case for Marathon, modeled in CadQuery around the board. Use the [bill of materials](../bom/) for the screen, membranes, and fasteners.

![The board in its case](renders/angle-front.png)

This assembly has been modeled but has yet to be printed. The screen dimensions come from the Surenoo drawing. The membrane dimensions come from a [Game Boy Color repair model](https://github.com/esp-cpp/esp-box-emu/tree/22b6844cb7fe8ea441ccc317a30a3a7ff74ba199). Before ordering, check the actual silicone travel, speaker depth, mute actuator, and cell against the [fit checklist](../fabrication/).

## What's here

| Path | What it is |
|---|---|
| `case.py` | Builds every part from the board's positions and writes `step/` and `stl/` |
| `board.py` | Reads the outline, case holes, and part positions from `pcb/marathon.kicad_pcb`, and exports the board's 3D models through `kicad-cli` |
| `render.py` | Writes `renders/` |
| `step/marathon-case.step` | Case parts, membranes, lens, shims, and speaker envelopes for FreeCAD or any STEP viewer |
| `stl/` | One STL per printed part, standing in its print orientation |
| `renders/` | The assembled case from the front and back, an exploded view, a section, and a 1280 x 640 social preview |

The shells measure 165.4 × 80.4 × 19.0 mm together, excluding the protruding buttons. The four corner screws clamp the PCB at the split between shells.

## Fit dimensions

Use the board's front view in the [fit sheet](../fabrication/fit-check.pdf). Coordinates below are in millimeters from the top left of the board's bounding box, with X increasing right and Y increasing down.

- **Mute switch.** SW2 sits at X 140, Y 71.5 on the sheet (KiCad X 160, Y 91.5). The 20.5 × 6.6 through opening clears the 19.5 × 5.6 plate. The 3 × 3 actuator travels 3 mm and stands about 4.5 mm above the case.
- **Speakers.** The left center is X 28, Y 62 and the right is X 130, Y 58 (KiCad X 48, Y 82 and X 150, Y 78). The rings have a 15.8 mm inside diameter.
- **Buttons.** Power, Start, Select, and the shoulders have 0.3 mm nominal free play. The CAD checks allow 0.25 to 0.35 mm at rest and check clearance through 0.75 mm of cap movement. The membrane caps rest on the domes. The D-pad pivot clears the screw head by 0.85 mm at rest.

## Build and render

```bash
uv run --no-project --python 3.12 --with cadquery==2.5.2 python case/case.py
uv run --no-project --python 3.12 --with cadquery==2.5.2 --with matplotlib python case/render.py
```

CadQuery 2.5.2 has no wheels for Python 3.14, so pin 3.12. The renders need the `org.kicad.KiCad`
Flatpak; they run `kicad-cli` in the same sandbox as `tools/render/render.py`, on a scratch copy of
`pcb/`. Rerun both after a layout change and commit the results. A rebuild rewrites the STEP file
even when nothing changed, as `tools/render/README.md` explains for the stand-in models.

## Tests

```bash
python3 -m unittest discover -s case/tests -p 'test_board.py'
python3 -m unittest discover -s case/tests -p 'test_render.py'
uv run --no-project --python 3.12 --with cadquery==2.5.2 python -m unittest discover -s case/tests -p 'test_case.py'
```

`test_case.py` exports the board through `kicad-cli` and checks the case against it: no part
overlaps the board's parts or another case part, at rest or pressed, the battery space from spec
022 stays clear, each cap reaches its switch or dome, and the body, fasteners, and STLs match the
spec. It takes about a minute and a half.

## Print

Quote these as separate nylon parts made by selective laser sintering (SLS). PCBWay lists a 1 mm minimum wall. The shell joint and button openings have 0.4 mm nominal clearance per side. Confirm the fit allowance with the service for the chosen finish. [PCBWay SLS process](https://www.pcbway.com/rapid-prototyping/3D-Printing/3D-Printing-SLS.html)

| STL | Print | Color |
|---|---|---|
| `front-shell.stl` | 1 | black |
| `back-shell.stl` | 1 | black |
| `cap-dpad.stl` | 1 | red |
| `cap-abxy.stl` | 4 | red |
| `cap-start-select.stl` | 2 | red |
| `cap-power.stl` | 1 | red |
| `shoulder.stl` | 2 | red |

## Hardware and assembly at home

The [purchasing list](../bom/) gives quantities and part numbers. The lens is a separate clear sheet, 71.2 × 55.0 × 0.5 mm with 1.7 mm corner radii. The [cutting outline](lens.dxf) uses millimeters. The 71.8 × 55.6 mm pocket in the front shell allows 0.3 mm per edge.

1. Install the four M2 inserts in the front shell. Dry-fit both shells around the bare board. Inspect the four USB-C shield-leg solder joints on the delivered board. Check the USB plug, mute actuator, speakers, battery plug, and wire bends before applying adhesive.
2. Check the board's power rails before soldering the Pi. Before the first charge, verify charge voltage and current with a battery simulator that can absorb charge current. Check the temperature input with the [resistor tests](../fabrication/) and with the sensor disconnected and shorted. See the [power checks](../planning/specs/011-POWER-DESIGN.md#finish-condition).
3. Secure the Pi on its four 5 mm spacers. Solder the header through both boards. Trim its front ends to about 0.3 mm, inspect and insulate the joints with polyimide tape, and check that the Pi boots. The screen covers these joints once fitted.
4. Dry-fit the panel over its supports and center the active area in the window. Check that all 18 flex contacts overlap the pads with a relaxed bend. Mark the flex position, check pin 1, and solder with the panel supported clear of the joint. The flex exits the right short edge of the panel and folds underneath it toward the solder pads. Keep a smooth bend. Rest the panel frame on four 8 × 2.5 mm insulating strips near its corners. Leave the factory back tape in place and count its thickness wherever it sits on a support. All layers between frame and board total 1.0 mm. Check clearance over the taped header and screw heads.
5. Solder the mute switch and speaker leads. Test the display and sound with the board accessible. Dry-fit the lens, gasket, caps, and membranes. Use one GBC D-pad membrane for each cluster. Check that the D-pad membrane sits flat around the Pi screw head, both membranes seat on their locating posts, and each button presses and releases freely.
6. Fit the lens from inside the front shell and tape it against the ledge. Place nominal 1 mm compressible foam around the glass, outside the window. The modeled gap is 0.6 mm. Seat the speakers facing the grilles and secure the cell after confirming its wiring and ratings.
7. Fit the board into the front shell USB-C first. Route the wires clear of the buttons and screw bosses. Fit the back with four M2 × 12 mm screws. With the case closed, test the screen, speakers, buttons, and ports again.

Remove the back shell to reach the microSD card and Pi ports.
