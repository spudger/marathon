"""Tests for case.py, against KiCad's STEP export of the board. They need CadQuery and the
org.kicad.KiCad Flatpak, so run them through uv:

    uv run --no-project --python 3.12 --with cadquery==2.5.2 python -m unittest discover -s case/tests -p 'test_case.py'

Expected values come from spec 027 (planning/specs/027-CASE-CONCEPT.md) and spec 022, as each test
says. Coordinates are the case's: board x, minus board y, and z up from the board's back.
"""

import math
import struct
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import cadquery as cq

import board
import case

PCB = board.read()
PARTS = case.build(PCB)
TMP = tempfile.TemporaryDirectory()
SCRATCH = Path(TMP.name)
# The switches a cap or shoulder button presses, and the mute switch, whose actuator moves.
PRESSED = ['SW1', 'SW18', 'SW19', 'SW20', 'SW21', 'SW2']
TOLERANCE = 0.01  # mm³ of overlap allowed for faces that touch


def solids(path):
    return [s for v in cq.importers.importStep(str(path)).vals() for s in v.Solids()]


BOARD_ALL = solids(board.export_step(SCRATCH / 'all.step'))
BOARD_STILL = solids(board.export_step(
    SCRATCH / 'still.step', refs=[r for r in PCB.refs() if r not in PRESSED]))
SWITCH = {ref: solids(board.export_step(SCRATCH / f'{ref}.step', refs=[ref], body=False))
          for ref in PRESSED}


def tearDownModule():
    TMP.cleanup()


def overlap(a, b):
    """Volume of the overlap of two shapes, 0 when their bounding boxes miss."""
    ba, bb = a.BoundingBox(), b.BoundingBox()
    if (ba.xmax < bb.xmin or bb.xmax < ba.xmin or ba.ymax < bb.ymin or bb.ymax < ba.ymin
            or ba.zmax < bb.zmin or bb.zmax < ba.zmin):
        return 0.0
    return a.intersect(b).Volume()


def box(x0, x1, y0, y1, z0, z1):
    """A box in board coordinates (y down), z up from the board's back."""
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, -y1, z0))


def shape(name):
    return PARTS[name].shape


class Parts(unittest.TestCase):
    def test_builds_every_part_spec_027_names(self):
        self.assertEqual(sorted(PARTS), sorted([
            'front-shell', 'back-shell', 'cap-dpad', 'cap-abxy', 'cap-start', 'cap-select',
            'cap-power', 'shoulder-l', 'shoulder-r', 'pad-dpad', 'pad-abxy', 'speaker-l',
            'speaker-r', 'lens', 'gasket', 'lcd-shims']))


class AtRest(unittest.TestCase):
    def test_no_case_part_overlaps_the_board_or_its_parts(self):
        for name in PARTS:
            for i, s in enumerate(BOARD_ALL):
                with self.subTest(part=name, solid=i):
                    self.assertLessEqual(overlap(shape(name), s), TOLERANCE)

    def test_no_two_case_parts_overlap(self):
        names = list(PARTS)
        for i, a in enumerate(names):
            for b in names[i + 1:]:
                with self.subTest(a=a, b=b):
                    self.assertLessEqual(overlap(shape(a), shape(b)), TOLERANCE)

    def test_battery_space_is_clear(self):
        # Spec 022: x 112 to 179, y 28 to 87, 11.3 mm deep from the board's back.
        space = box(112, 179, 28, 87, -11.3, 0)
        for name in PARTS:
            with self.subTest(part=name):
                self.assertLessEqual(overlap(shape(name), space), TOLERANCE)


class Reach(unittest.TestCase):
    """Check free play at rest and membrane registration."""

    def gap(self, low, high, minimum=0, maximum=0.2):
        self.assertGreaterEqual(round(high - low, 3), minimum)
        self.assertLessEqual(round(high - low, 3), maximum)

    def test_stems_reach_their_switches(self):
        for name, ref in (('cap-power', 'SW1'), ('cap-start', 'SW18'), ('cap-select', 'SW19')):
            with self.subTest(cap=name):
                top = max(s.BoundingBox().zmax for s in SWITCH[ref])
                self.gap(top, shape(name).BoundingBox().zmin, 0.25, 0.35)

    def test_membranes_register_on_two_pins_and_rest_on_the_board(self):
        # GBC reference: holes about 2.57 mm and opposite domes 16 mm apart. Both
        # membranes have a 5.5 mm center opening and the same orientation.
        for pad, refs in [('pad-dpad', ('SW10', 'SW11', 'SW12', 'SW13')),
                          ('pad-abxy', ('SW14', 'SW15', 'SW16', 'SW17'))]:
            _, (cx, cy) = case.contacts(PCB, refs)
            sheet = PARTS[pad].sheet
            self.assertFalse(sheet.isInside(cq.Vector(cx, -cy, 1.15)))
            for dx, dy in [(-11.56, -9.83), (11.81, 9.98)]:
                for height in (1.4, 1.8):
                    p = cq.Vector(cx + dx, -(cy + dy), height)
                    self.assertFalse(sheet.isInside(p))
                    self.assertTrue(shape('front-shell').isInside(p))
            for dx, dy in [(8, 0), (-8, 0), (0, 8), (0, -8)]:
                self.assertTrue(shape(pad).isInside(cq.Vector(cx + dx, -(cy + dy), 4.4)))

    def test_face_caps_rest_on_their_domes(self):
        for cap, pad, refs in (('cap-dpad', 'pad-dpad', ('SW10', 'SW11', 'SW12', 'SW13')),
                               ('cap-abxy', 'pad-abxy', ('SW14', 'SW15', 'SW16', 'SW17'))):
            for ref in refs:
                x, y = PCB.at(ref)
                column = box(x - 1, x + 1, y - 1, y + 1, -1, 20)
                with self.subTest(ref=ref):
                    dome = shape(pad).intersect(column).BoundingBox().zmax
                    self.gap(dome, shape(cap).intersect(column).BoundingBox().zmin)

    def test_shoulder_flanges_reach_their_plungers(self):
        for name, ref in (('shoulder-l', 'SW20'), ('shoulder-r', 'SW21')):
            with self.subTest(button=name):
                plunger = -max(s.BoundingBox().ymax for s in SWITCH[ref])  # board y of its tip
                flange = -shape(name).BoundingBox().ymin
                self.gap(flange, plunger, 0.25, 0.35)
                bb = shape(name).BoundingBox()
                self.assertGreaterEqual(bb.zmin, 1.3)
                self.assertLessEqual(bb.zmax, 4.2)


class InMotion(unittest.TestCase):
    """Spec 027: the first check holds through each part's motion. What a part presses is left
    out, since the real one moves with it; the switch's body stays in."""

    # Switch bodies without their actuators, from tools/render/models.py's stand-ins.
    BODIES = {
        'SW1': (3.5, 3.2, 1.0), 'SW18': (3.5, 3.2, 1.0), 'SW19': (3.5, 3.2, 1.0),
        'SW20': (3.5, 2.9, 1.25), 'SW21': (3.5, 2.9, 1.25), 'SW2': (19.5, 5.6, 5.0),
    }

    @classmethod
    def setUpClass(cls):
        still = list(BOARD_STILL)
        for ref, (w, d, h) in cls.BODIES.items():
            x, y = PCB.at(ref)
            still.append(box(x - w / 2, x + w / 2, y - d / 2, y + d / 2, 1.0, 1.0 + h))
        cls.still = still
        cls.others = {n: p.shape for n, p in PARTS.items()}

    def clear(self, name, moved):
        for i, s in enumerate(self.still):
            self.assertLessEqual(overlap(moved, s), TOLERANCE, f'{name} hits board solid {i}')
        for other, s in self.others.items():
            if other == name or other.startswith('pad-'):
                continue
            self.assertLessEqual(overlap(moved, s), TOLERANCE, f'{name} hits {other}')
        # The pad's sheet stays in; its domes move with the cap.
        for pad in ('pad-dpad', 'pad-abxy'):
            self.assertLessEqual(overlap(moved, PARTS[pad].sheet), TOLERANCE, f'{name} hits {pad}')

    def test_dpad_center_stops_on_the_low_screw_before_opposing_contacts_close(self):
        _, (cx, cy) = case.contacts(PCB, ('SW10', 'SW11', 'SW12', 'SW13'))
        self.assertEqual((cx, cy), (37.5, 54.5))
        column = box(cx - 1, cx + 1, cy - 1, cy + 1, 1.2, 3.5)
        screw = max(s.intersect(column).BoundingBox().zmax for s in BOARD_ALL
                    if overlap(s, column) > TOLERANCE)
        pivot = shape('cap-dpad').intersect(column).BoundingBox().zmin
        # The physical head stands 0.6 mm above the 1.0 mm main board. KiCad puts J1
        # on the rear model plane, 0.085 mm outside the board datum used by the enclosure.
        self.assertAlmostEqual(pivot - 1.6, 0.85, places=2)
        self.assertGreater(pivot - screw, 0.70)
        self.assertLess(pivot - screw, 0.96)

    def test_dpad_tipped_about_each_arm(self):
        # The 21 mm cross bears on the opposite flange flat, 11.5 mm from center.
        # A 1 mm press at the dome center is the design travel, pending a physical check.
        _, (cx, cy) = case.contacts(PCB, ('SW10', 'SW11', 'SW12', 'SW13'))
        angle = math.degrees(math.asin(1.0 / (11.5 + 8.0)))
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            with self.subTest(arm=(dx, dy)):
                px, py = cx - 11.5 * dx, cy - 11.5 * dy
                pivot = cq.Vector(px, -py, 5.5)
                # The arm points along (dx, -dy) here; z cross that tips it down.
                axis = cq.Vector(dy, dx, 0)
                moved = shape('cap-dpad').rotate(pivot, pivot + axis, angle)
                x, y = cx + 8 * dx, cy + 8 * dy
                low = moved.intersect(box(x - 0.05, x + 0.05, y - 0.05, y + 0.05, -1, 20))
                self.assertAlmostEqual(low.BoundingBox().zmin, 3.5, delta=0.05)  # pressed 1 mm
                self.clear('cap-dpad', moved)
                # Check the higher nominal head as well as KiCad's exported rear-mounted J1.
                head = cq.Solid.makeCylinder(2.5, 0.6, cq.Vector(cx, -cy, 1.0))
                self.assertLessEqual(overlap(moved, head), TOLERANCE)

    def test_dpad_diagonals_clear_the_screw(self):
        # The diagonal tangent on the rounded flange is 10.985 mm from center.
        # Each pressed dome center projects 5.657 mm along that diagonal.
        for dx, dy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
            pivot = cq.Vector(37.5 - dx * 7.768, -54.5 - dy * 7.768, 5.5)
            axis = cq.Vector(-dy, dx, 0)
            angle = math.degrees(math.asin(1 / 16.642))
            moved = shape('cap-dpad').rotate(pivot, pivot + axis, angle)
            self.assertGreaterEqual(moved.BoundingBox().zmin, 1.70)
            self.clear('cap-dpad', moved)

    # Allow for switch height variation and full actuator travel.
    SWITCH_STROKE = 0.75

    def test_caps_pressed_through_their_travel(self):
        for name, travel in (('cap-start', self.SWITCH_STROKE),
                             ('cap-select', self.SWITCH_STROKE), ('cap-power', self.SWITCH_STROKE)):
            with self.subTest(cap=name):
                self.clear(name, shape(name).translate(cq.Vector(0, 0, -travel)))

    def test_each_face_button_can_move_with_its_neighbors_at_rest(self):
        caps = shape('cap-abxy').Solids()
        self.assertEqual(len(caps), 4)
        for i, cap in enumerate(caps):
            for travel in (0.5, 1.0):
                with self.subTest(button=i, travel=travel):
                    moved = cap.translate(cq.Vector(0, 0, -travel))
                    self.clear('cap-abxy', moved)
                    for j, neighbor in enumerate(caps):
                        if i != j:
                            self.assertGreater(moved.distance(neighbor), 1.0)

    def test_shoulders_pressed_through_their_travel(self):
        for name in ('shoulder-l', 'shoulder-r'):
            with self.subTest(button=name):
                # Toward the board: +y in board coordinates is -y here.
                self.clear(name, shape(name).translate(cq.Vector(0, -self.SWITCH_STROKE, 0)))

    def test_mute_faceplate_and_knob_clear_the_shell(self):
        x, y = PCB.at('SW2')
        envelope = box(x - 10, x + 10, y - 3, y + 3, 5.5, 10)
        self.assertLessEqual(overlap(envelope, shape('front-shell')), TOLERANCE)

class Size(unittest.TestCase):
    def test_body_is_165_4_by_80_4_by_19_mm(self):
        # The board plus 0.3 mm play and a 2.4 mm wall per side, with a 19 mm body.
        bb = shape('front-shell').fuse(shape('back-shell')).BoundingBox()
        self.assertAlmostEqual(bb.xlen, 165.4, places=2)
        self.assertAlmostEqual(bb.ylen, 80.4, places=2)
        self.assertAlmostEqual(bb.zmin, -12.5, places=2)
        self.assertAlmostEqual(bb.zmax, 6.5, places=2)

    def test_shell_joint_has_two_one_mm_walls_and_clearance(self):
        # Across a straight part of the shell seam. The gap is between separately printed parts.
        x, y = PCB.x0, 60
        strip = box(x - 4, x, y - 0.01, y + 0.01, -0.76, -0.74)
        skirt = shape('front-shell').intersect(strip)
        rebate = shape('back-shell').intersect(strip)
        self.assertAlmostEqual(skirt.BoundingBox().xlen, 1.0, places=2)
        self.assertAlmostEqual(rebate.BoundingBox().xlen, 1.0, places=2)
        self.assertAlmostEqual(skirt.distance(rebate), 0.4, places=2)

    def test_lens_fits_the_pocket_with_clearance(self):
        _, pocket, _ = case.lcd(PCB)
        bb = shape('lens').BoundingBox()
        self.assertAlmostEqual(bb.xlen, 71.2, places=2)
        self.assertAlmostEqual(bb.ylen, 55.0, places=2)
        self.assertAlmostEqual(bb.zlen, 0.5, places=2)
        self.assertAlmostEqual((pocket[1] - pocket[0] - bb.xlen) / 2, 0.3, places=2)
        self.assertAlmostEqual((pocket[3] - pocket[2] - bb.ylen) / 2, 0.3, places=2)


class Plate(unittest.TestCase):
    """Pockets in the front plate's inside make room for the cap flanges (to z 5.5), the
    and speakers leave at least 1.0 mm of plate over them."""

    def assert_pocket_under_plate(self, x, y):
        shell = shape('front-shell')
        self.assertFalse(shell.isInside(cq.Vector(x, -y, 5.1)))   # the pocket
        for z in (5.6, 6.4):                                      # 1.0 mm of plate
            self.assertTrue(shell.isInside(cq.Vector(x, -y, z)), z)

    def test_plate_over_the_cap_flanges(self):
        # Sample the strip of plate above each flange, outside its 0.4 mm running clearance.
        _, (cx, cy) = case.contacts(PCB, ('SW10', 'SW11', 'SW12', 'SW13'))
        points = {'cap-dpad': (cx + 11.05, cy)}
        for ref in ('SW14', 'SW15', 'SW16', 'SW17'):
            x, y = PCB.at(ref)
            points[f'cap-abxy {ref}'] = (x + 4.30, y)
        for name, ref in (('cap-start', 'SW18'), ('cap-select', 'SW19')):
            x, y = PCB.at(ref)
            points[name] = (x, y + 2.25)
        x, y = PCB.at('SW1')
        points['cap-power'] = (x + 3.0, y)
        for name, (x, y) in points.items():
            with self.subTest(cap=name):
                self.assert_pocket_under_plate(x, y)

    def test_cap_flange_and_skin_are_at_least_one_mm(self):
        cap = shape('cap-abxy')
        x, y = PCB.at('SW14')
        # Check near the outside of the 4.75 mm-radius flange as well as its bearing face.
        sample = box(x + 4.69, x + 4.71, y - 0.01, y + 0.01, 0, 20)
        flange = cap.intersect(sample).BoundingBox()
        skin = shape('front-shell').intersect(sample).BoundingBox()
        self.assertGreaterEqual(round(flange.zlen, 2), 1)
        self.assertGreaterEqual(round(skin.zlen, 2), 1)

    def test_panel_shims_support_the_frame_and_clear_the_fold(self):
        shims = shape('lcd-shims').Solids()
        self.assertEqual(len(shims), 4)
        for shim in shims:
            bb = shim.BoundingBox()
            self.assertAlmostEqual(bb.xlen, 8, places=2)
            self.assertAlmostEqual(bb.ylen, 2.5, places=2)
            self.assertAlmostEqual(bb.zmin, 1.0, delta=0.01)
            self.assertAlmostEqual(bb.zmax, 2.0, delta=0.01)
            # The 2.5 mm support band is inside the backing frame at either long side.
            self.assertTrue(bb.ymax < -75 or bb.ymin > -29)

    def test_lcd_back_clears_both_front_screw_heads(self):
        # The other two Pi mount holes are outside the panel. The lowest possible back
        # over either of these two screw heads must clear its nominal head and any pin ends.
        for x, y in ((95.5, 31.5), (95.5, 54.5)):
            column = box(x - 0.1, x + 0.1, y - 0.1, y + 0.1, 1.85, 2.25)
            lcd_back = min(s.intersect(column).BoundingBox().zmin for s in BOARD_ALL
                           if overlap(s, column) > 0.001)
            self.assertGreaterEqual(lcd_back - 1.6, 0.39)

    def test_window_tracks_asymmetric_lcd_active_area(self):
        window, _, _ = case.lcd(PCB)
        self.assertEqual(tuple(round(v, 2) for v in window), (64.15, 129.95, 27.2, 76.8))

    def test_plate_over_the_speakers(self):
        # A point inside each speaker's ring, outside its grille (5.5 mm across its holes).
        for x, y in ((48, 82), (150, 78)):
            with self.subTest(speaker=(x, y)):
                self.assert_pocket_under_plate(x + 6.5, y)

    def test_shell_clears_full_glass_outside_the_lens(self):
        edge = box(132, 138.7, 25, 79, 4.395, 4.89)
        self.assertLessEqual(overlap(edge, shape('front-shell')), TOLERANCE)
        self.assertTrue(shape('front-shell').isInside(cq.Vector(136, -52, 5.1)))

    def test_usb_pocket_stays_under_the_front_edge_fillet(self):
        # At the plug overmold edge the pocket's top is z 5.38 and the edge fillet starts at 5.5.
        x, _ = PCB.at('J4')
        shell = shape('front-shell')
        self.assertFalse(shell.isInside(cq.Vector(x + 4.0, -96.8, 5.2)))
        self.assertTrue(shell.isInside(cq.Vector(x + 4.0, -96.8, 5.45)))

    def test_gasket_bears_on_the_lcd_glass_under_the_lens(self):
        # On the glass outside the active area, at board (131, 53): the gasket starts at the
        # glass's top, and the lens sits at least 0.5 mm above it.
        column = box(130.5, 131.5, 52.5, 53.5, -1, 20)
        glass = max(s.intersect(column).BoundingBox().zmax for s in BOARD_ALL
                    if overlap(s, column) > 0)
        # KiCad's exported board surface is 0.005 mm below the nominal 1 mm top.
        self.assertAlmostEqual(shape('gasket').BoundingBox().zmin, glass, delta=0.01)
        self.assertGreaterEqual(shape('lens').BoundingBox().zmin - glass, 0.5)


class Fasteners(unittest.TestCase):
    """The insert hole runs from z 1.0 to 5.0, a 2 mm bore on to 5.5; the M2 x 12 mm
    screw's head seats 4.5 mm into the back face, at z -8.0, so its tip ends at z 4.0."""

    def inside(self, name, x, y, z):
        return shape(name).isInside(cq.Vector(x, -y, z))

    def test_front_boss_is_open_to_the_bore_s_end(self):
        for x, y in PCB.holes:
            with self.subTest(hole=(x, y)):
                for z in (1.2, 3.0, 4.4, 5.4):
                    self.assertFalse(self.inside('front-shell', x, y, z), z)
                self.assertTrue(self.inside('front-shell', x, y, 5.6))
                self.assertTrue(self.inside('front-shell', x + 1.9, y, 3.0))  # insert wall

    def test_insert_has_four_mm_of_bore_and_wall_around_it(self):
        # CNC Kitchen M2 x 3 specifies a 3.2 mm hole, L + 1 mm deep, with 1.3 mm of wall.
        for x, y in PCB.holes:
            self.assertFalse(self.inside('front-shell', x + 1.59, y, 4.99))
            self.assertTrue(self.inside('front-shell', x + 2.91, y, 3.0))

    def test_back_boss_has_a_counterbore_and_a_clearance_hole(self):
        for x, y in PCB.holes:
            with self.subTest(hole=(x, y)):
                self.assertFalse(self.inside('back-shell', x + 1.6, y, -8.1))  # counterbore
                self.assertTrue(self.inside('back-shell', x + 1.6, y, -7.9))   # seat
                self.assertFalse(self.inside('back-shell', x, y, -5.0))        # clearance hole
                self.assertTrue(self.inside('back-shell', x + 2.0, y, -5.0))   # boss wall


class Printed(unittest.TestCase):
    # Every printed part, as one STL each, in its print orientation, with
    # its height on the bed: shells 8.0 mm (front face to skirt) and 13.2 mm (back face to the
    # USB-C tab), caps from flange or stem to top, shoulder buttons standing on the flange's face.
    HEIGHTS = {
        'front-shell': 8.0, 'back-shell': 13.2, 'cap-dpad': 5.55, 'cap-abxy': 3.5,
        'cap-start-select': 4.4, 'cap-power': 3.4, 'shoulder': 5.3,
    }

    @classmethod
    def setUpClass(cls):
        cls.out = SCRATCH / 'out'
        case.write_all(PARTS, cls.out)

    def test_each_printed_part_is_one_valid_solid(self):
        for name, part in PARTS.items():
            if part.stl:
                with self.subTest(part=name):
                    self.assertTrue(part.shape.isValid())
                    self.assertTrue(part.print_shape.isValid())
                    self.assertEqual(len(part.print_shape.Solids()), 1)

    def test_writes_one_stl_per_printed_part_on_the_bed(self):
        self.assertEqual(sorted(p.name for p in (self.out / 'stl').iterdir()),
                         sorted(f'{n}.stl' for n in self.HEIGHTS))
        for name, height in self.HEIGHTS.items():
            with self.subTest(part=name):
                zs = stl_z(self.out / 'stl' / f'{name}.stl')
                self.assertAlmostEqual(min(zs), 0.0, places=3)
                self.assertAlmostEqual(max(zs), height, places=2)

    def test_laser_cut_lens_has_one_closed_outline_in_mm(self):
        import ezdxf

        path = self.out / 'lens.dxf'
        doc = ezdxf.readfile(path)
        self.assertEqual(doc.units, ezdxf.units.MM)
        self.assertEqual(sorted(e.dxftype() for e in doc.modelspace()), ['ARC'] * 4 + ['LINE'] * 4)
        cut = cq.importers.importDXF(str(path)).val()
        self.assertEqual(len(cut.Wires()), 1)
        self.assertTrue(cut.Wires()[0].IsClosed())
        self.assertAlmostEqual(cut.Area(), shape('lens').Volume() / 0.5, places=3)
        bb = cut.BoundingBox()
        self.assertAlmostEqual(bb.xlen, 71.2, places=2)
        self.assertAlmostEqual(bb.ylen, 55.0, places=2)
        self.assertAlmostEqual(bb.zmin, 0.0, places=2)

    def test_writes_the_assembly_as_step(self):
        step = self.out / 'step' / 'marathon-case.step'
        self.assertEqual(len(solids(step)), len(solids_in(PARTS)))


def stl_z(path):
    """Every vertex's z in a binary STL."""
    data = path.read_bytes()
    (count,) = struct.unpack_from('<I', data, 80)
    if len(data) != 84 + 50 * count:
        raise ValueError(f'{path}: not a binary STL of {count} triangles')
    return [struct.unpack_from('<f', data, 84 + 50 * i + 12 + 12 * v + 8)[0]
            for i in range(count) for v in range(3)]


def solids_in(parts):
    return [s for p in parts.values() for s in p.shape.Solids()]


if __name__ == '__main__':
    unittest.main()
