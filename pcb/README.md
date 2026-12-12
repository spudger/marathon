# PCB

KiCad 10 project for the Marathon main board. Open `marathon.kicad_pro`. The schematic lives here with the layout because KiCad keeps a project's files in one folder.

**Status:** Phase 4, in progress. **Not ready for fabrication.**

- 160 x 75 mm, 2 layers.
- Placed: every part. The Raspberry Pi mounts on the back, inside the outline and clear of the battery area.
- Routed: every net, with ground pours on both layers that fill the rounded corners.
- The four Pi hardware positions have copper keepouts on both faces. The front screw heads are 5 mm in diameter, and each rear hex spacer is 5 mm across its flats.
- Four plated M2 case holes (H1 to H4), tied to GND, 5 mm in from each edge.
- 13 test pads (TP1 to TP13) on the back, labeled with their net names, outside the Pi, the microSD card's overhang, the battery and the antenna areas.
- The `PI_ANTENNA_KEEPOUT` rule area keeps tracks, vias, pads and pours off both layers under the Pi Zero 2 W's antenna, plus 5 mm on three sides and 4.2 mm on the left. The antenna sits on the Pi's edge opposite the GPIO header, between the mini-HDMI and USB data ports.
- U2 (PCM5102A) and U3 (PAM8403) use their library footprints flipped to the back, so their pin order matches the parts (fixed 2026-11-06). Their capacitors moved with them, and each bypass capacitor sits at the pin the schematic names.
- J2 has 18 hand-solder pads, 0.45 × 5.10 mm on 0.8 mm pitch. Their length covers up to 2 mm less flex reach than the flat-fold drawing. Check overlap and access for the iron with the actual panel in the window. The membrane contacts are spaced 16 mm between opposite buttons. The five Alps switches use published land patterns. Their footprint names retain `PROVISIONAL` until the first physical fit check.
- `marathon.kicad_dru` allows 0.12 mm clearance inside the U5 (SOT-563) and U6 (TSOT-23-8) courtyards, whose stock land patterns put pads 0.15 mm apart.
- The BQ25616 uses a project copy of KiCad's RTW footprint with four 0.3 mm vias in the exposed pad. Five stencil openings avoid the drills and cover 56% of the pad. Confirm via treatment with the assembler.
- The stackup sets a black solder mask and an ENIG finish on the 1.0 mm board.
- `Marathon.3dshapes/` holds stand-in 3D models for the project footprints, and BT1 is a board-only stand-in for the battery. `tools/render/` builds them and the renders.

## Renders

![The board from the front](renders/angle-front.png)
![The board from the back](renders/angle-back.png)

Flat views: [`renders/top.png`](renders/top.png) and [`renders/bottom.png`](renders/bottom.png). To rebuild them, see [`../tools/render/README.md`](../tools/render/README.md).

## Checks

| Check | Result |
|-------|--------|
| ERC | 0 violations |
| DRC | 0 errors, 0 warnings |
| Unrouted connections | 0 |
| Schematic / PCB parity | 0 issues |

To re-run them from the repo root:

```bash
kicad-cli sch erc pcb/marathon.kicad_sch
kicad-cli pcb drc --refill-zones --schematic-parity pcb/marathon.kicad_pcb
```

## Quote files

Use the [Gerbers, drills, placements, and checklist](../fabrication/) from this revision.

## Rebuild the shop BOM

From the repository root, export the schematic and both placement sides from the same revision. The checker compares every SMT reference, footprint, and value before writing the [factory parts list](../bom/board-assembly.csv). Use the [home assembly list](../bom/README.md#parts-for-home-assembly) for the remaining parts.

```bash
work=$(mktemp -d) &&
kicad-cli sch export bom --fields Reference,QUANTITY,Value,Footprint,Manufacturer,MPN,LCSC,Assembly \
  --labels Reference,Quantity,Value,Footprint,Manufacturer,MPN,LCSC,Assembly \
  --ref-range-delimiter '' --group-by Manufacturer,MPN,Value,Footprint,Assembly \
  -o "$work/schematic.csv" pcb/marathon.kicad_sch &&
kicad-cli pcb export pos --format csv --side both --units mm --smd-only \
  -o "$work/positions.csv" pcb/marathon.kicad_pcb &&
python3 bom/export_assembly.py "$work/schematic.csv" "$work/positions.csv" > "$work/board-assembly.csv" &&
cp "$work/board-assembly.csv" bom/board-assembly.csv &&
printf 'Placement file for this revision: %s/positions.csv\n' "$work"
```

Keep `positions.csv` with the Gerbers, drills, and factory BOM when releasing the board. Use the shop's placement preview to confirm pin 1, polarity, side, and rotation against the assembly drawing.
