# Fit the bare display and Game Boy Color membranes

- **Status:** built
- **Issue:** spudger/marathon#33
- **PRs:** spudger/marathon#34
- **Draft:** none
- **Spec:** none (one PR)

## Goal

Fit one non-touch Z320IT010 panel with the ILI9341 controller and two Game Boy Color D-pad membranes to the handheld.

## Decisions

The owner will buy a populated board and loose case parts and assemble them at home. Use the Surenoo STP0320A1-240320 non-touch drawing and the FunnyPlaying GBC D-pad pattern. Keep the 160 by 75 mm board, the screen body center, and the ABXY center. Center the D-pad over the Pi mounting hole so the contacts clear the drill. Derive the flex landing, active window, and buttons from these parts. Distinguish a dimension in a drawing from a fit checked on hardware.

## What else uses this

- `rg -n 'J2|LCD_3.2in' pcb tools/render case` finds the schematic, board, footprint, LCD model, case, and their tests. Update their common coordinate assumptions. Regenerate their renders and exported assemblies.
- `rg -n 'silicone pads|24 mm' README.md documentation case bom` finds the road map, parts list, and assembly notes. Correct the current build instructions. Preserve prototype records.
- `rg -n 'backlight|touch panel' documentation/PIN_MAPPING.md` finds the pin assignment and current estimate. Check both against the panel drawing.

## Files and ownership

| Files | Work |
| --- | --- |
| `pcb/marathon.kicad_pcb`, `pcb/marathon.kicad_sch`, `pcb/Marathon.pretty/`, `pcb/marathon_symbols.kicad_sym`, `tools/render/tests/test_board.py` | Board contact pattern, display landing, silk and fabrication layers, assembly attributes, routing, and checks |
| `tools/render/models.py`, `tools/render/tests/test_models.py`, `pcb/Marathon.3dshapes/`, `pcb/renders/` | Screen geometry, fold, and board views |
| `case/case.py`, `case/tests/`, `case/step/`, `case/stl/`, `case/renders/` | Button locations, membrane, screen window, clearance checks, and case exports |
| `bom/README.md`, `case/README.md`, `pcb/README.md`, `documentation/PROJECT_PLAN.md`, `documentation/PIN_MAPPING.md` | Purchasing, part dimensions, build status, and remaining fit checks |

## Finish condition

1. Run the four verify-marathon drives. Expect zero ERC violations, DRC errors, DRC warnings, unrouted connections, and parity errors. Inspect both board faces and the main-to-head BOM change.
2. Run the board, render, model, and case unittest commands in the two render guides. Expect exit zero. Build the changed models and inspect the assembled views.
3. Cross-check the purchase quantities against the supplier packaging, screen drawing, schematic BOM, board placements, and case assembly. Correct conflicting current instructions.

## Review focus

Check the display's pin-one end after folding. Check for hidden shell or button collisions at full travel. Check that the manually soldered screen is excluded from machine placement and paste. Identify procurement items without a confirmed ordering code.

## Status

- [x] Board and routes
- [x] Mechanical fit
- [x] BOM and assembly records

### Task 1: Board and routes

Prerequisites: inspect page four of the Surenoo drawing and confirm the folded contact orientation before assigning pin one.

- [x] **Write the failing tests** in `tools/render/tests/test_board.py` for opposite contact centers at 16 mm in both clusters and the LCD landing along a short edge.
- [x] **Red run:** `python3 -m unittest discover -s tools/render/tests -p test_board.py`. The current control spacing is 24 mm. The current LCD pads run along the long edge.
- [x] **Implement** the matched screen landing and contact placements, update board annotations, and reconnect moved copper with the existing net assignments. Communicate the final J2 pose and drawing transform to the mechanical unit.
- [x] **Green run and proof:** run the board tests and the KiCad DRC with schematic parity. Expect no disconnections or new violations.
- [x] Commit the verified layout with the related source files.

### Task 2: Mechanical fit

Prerequisites: use final control centers (37.5, 54.5) and (157, 53). Coordinate the J2 transformation with the board unit.

- [x] **Write the failing tests** for the short-edge flex, 2.40 mm maximum panel thickness excluding tape, and the active window alignment. Update tests that depend on the previous cap sizes.
- [x] **Red run:** run the model and case tests named in their READMEs. The old panel has its flex on the 77.4 mm edge.
- [x] **Implement** the panel, case openings, and membrane from the source dimensions. Keep the four caps separate when pressed. Regenerate only affected outputs.
- [x] **Green run and proof:** run the case and model tests, export the assembly and STLs, and render the board and case. Inspect fit in the assembly.
- [x] Commit the models and exports after the real layout is available.

### Task 3: BOM and assembly records

Prerequisites: compare the live retail offers with the Surenoo drawing and the manufacturer's variant descriptions.

- [x] **Write the failing tests** as an audit of the existing BOM against the purchasing decisions. The current rows omit Z320IT010 and the number of GBC sets.
- [x] Correct the screen variant, button set quantity, hand-fit items, sourcing, and estimates. Reconcile the current BOM with the schematic export. Keep the provisional cell and unresolved mechanical hardware clearly labeled.
- [x] Check that a reader can distinguish the 14-pin prototype from the final bare panel, unused parts in a membrane kit from required parts, and owner assembly from shop assembly.
- [x] Commit the purchasing instructions and check them against the assembled board.

## Execution

Work in the issue 33 worktree. Record any remaining physical fit or electrical uncertainty. The owner approves purchases and the finished PR.

The first contact layout would have crossed a Pi mounting hole. The final D-pad uses that hole as its pivot. The installed supports hold the panel 1.0 mm above the board. The extended solder pads allow 0 to 2 mm of lost ribbon reach relative to the flat fold in the drawing. The factory CSV covers 69 placements and excludes the hand-soldered parts. First-build fit and electrical tests remain open.
