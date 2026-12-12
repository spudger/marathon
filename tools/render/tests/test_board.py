"""Checks that the board and its project footprints are set up for the renders.

Run: python3 -m unittest discover -s tools/render/tests -p 'test_board.py'
"""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PCB = ROOT / 'pcb'
BOARD = (PCB / 'marathon.kicad_pcb').read_text()
MODEL_DIR = '${KIPRJMOD}/Marathon.3dshapes/'


def block(text, start):
    """The balanced s-expression that opens at index start."""
    depth = 0
    for i in range(start, len(text)):
        if text[i] == '(':
            depth += 1
        elif text[i] == ')':
            depth -= 1
            if depth == 0:
                return text[start:i + 1]
    raise ValueError('unbalanced')


def footprint(ref):
    for m in re.finditer(r'\n\t\(footprint "', BOARD):
        fp = block(BOARD, m.start() + 2)
        if re.search(r'\(property "Reference" "%s"' % re.escape(ref), fp):
            return fp
    raise AssertionError(f'no footprint {ref} on the board')


def models(text):
    return re.findall(r'\(model "([^"]+)"', text)


class Stackup(unittest.TestCase):
    def setUp(self):
        m = re.search(r'\(stackup\b', BOARD)
        self.assertIsNotNone(m, 'the board defines no stackup')
        self.stackup = block(BOARD, m.start())

    def layer(self, name):
        m = re.search(r'\(layer "%s"' % re.escape(name), self.stackup)
        self.assertIsNotNone(m, f'stackup has no {name}')
        return block(self.stackup, m.start())

    def test_both_masks_are_opaque_black(self):
        # KiCad's "Black" preset is translucent enough that the board's tan core shows through and
        # renders brown, so the masks use a near-black at 95% opacity: #RRGGBBAA, each RGB at most
        # 0x14 and alpha at least 0xF0.
        for name in ('F.Mask', 'B.Mask'):
            m = re.search(r'\(color "#([0-9A-Fa-f]{8})"\)', self.layer(name))
            self.assertIsNotNone(m, f'{name} has no #RRGGBBAA color')
            r, g, b, a = (int(m.group(1)[i:i + 2], 16) for i in (0, 2, 4, 6))
            self.assertLessEqual(max(r, g, b), 0x14)
            self.assertGreaterEqual(a, 0xF0)

    def test_finish_is_enig(self):
        # bom/README.md decision log, 2026-09-22: ENIG finish.
        self.assertIn('(copper_finish "ENIG")', self.stackup)

    def test_layers_add_up_to_the_1_mm_board(self):
        # bom/README.md decision log, 2026-09-22: 1.0 mm board.
        total = sum(float(t) for t in re.findall(r'\(thickness ([0-9.]+)\)', self.stackup))
        self.assertAlmostEqual(total, 1.0, places=6)


class StandInModels(unittest.TestCase):
    PARTS = {
        'J1': 'RaspberryPi_Zero_2W_StandIn.step',
        'J2': 'LCD_3.2in_ILI9341_StandIn.step',
        'SW1': 'SW_Alps_SKTHACE010_StandIn.step',
        'SW18': 'SW_Alps_SKTHACE010_StandIn.step',
        'SW19': 'SW_Alps_SKTHACE010_StandIn.step',
        'SW20': 'SW_Alps_SKSCLDE010_StandIn.step',
        'SW21': 'SW_Alps_SKSCLDE010_StandIn.step',
        'SW2': 'SS12F15_G5_StandIn.step',
        'BT1': 'Battery_LiPo_105063_StandIn.step',
    }

    def test_each_part_on_the_board_points_at_its_model(self):
        for ref, name in self.PARTS.items():
            with self.subTest(ref=ref):
                self.assertEqual(models(footprint(ref)), [MODEL_DIR + name])

    def test_each_model_file_exists(self):
        for name in set(self.PARTS.values()):
            with self.subTest(name=name):
                self.assertTrue((PCB / 'Marathon.3dshapes' / name).is_file())

    def test_library_footprints_match_the_board(self):
        # An update from the library must keep the models.
        for ref, name in self.PARTS.items():
            lib = re.search(r'"Marathon:([^"]+)"', footprint(ref)).group(1)
            text = (PCB / 'Marathon.pretty' / f'{lib}.kicad_mod').read_text()
            with self.subTest(ref=ref):
                self.assertEqual(models(text), [MODEL_DIR + name])


class DisplayAndControls(unittest.TestCase):
    def test_membrane_contact_centers(self):
        # Two GBC D-pad membranes, each with 16 mm between opposite contacts.
        expected = {'SW10': (37.5, 46.5), 'SW11': (37.5, 62.5), 'SW12': (29.5, 54.5), 'SW13': (45.5, 54.5),
                    'SW14': (165, 53), 'SW15': (157, 61), 'SW16': (157, 45), 'SW17': (149, 53)}
        for ref, xy in expected.items():
            with self.subTest(ref=ref):
                at = re.search(r'\n\t\t\(at ([^ ]+) ([^) ]+)', footprint(ref))
                self.assertEqual(tuple(map(float, at.groups())), xy)

    def test_folded_screen_landing(self):
        # STP0320A1 drawing, page 4, turned counterclockwise with the flex at the right.
        # Pin 1 is 6.14 mm below the panel centerline. Its folded tip sits 17.76 mm
        # in from the body edge, with 2.20 mm of exposed contact on this face.
        fp = footprint('J2')
        at = re.search(r'\n\t\t\(at ([^)]*)\)', fp)
        self.assertEqual(tuple(map(float, at[1].split())), (122.04, 51.34, 90))
        for index in range(18):
            pad = block(fp, fp.index(f'(pad "{index + 1}" '))
            at = re.search(r'\(at ([^)]*)\)', pad)
            x, y = map(float, at[1].split()[:2])
            self.assertAlmostEqual(x, (index - 8.5) * 0.8)
            length = float(re.search(r'\(size 0.45 ([0-9.]+)\)', pad)[1])
            # On-board +x points toward the flex exit. Check the full contact
            # length with 0 to 2 mm of reach lost to the drop and bend.
            left, right = 122.04 + y - length / 2, 122.04 + y + length / 2
            for loss in (0, 1, 2):
                tip = 138.70 - 17.76 + loss
                self.assertLessEqual(left, tip - 0.20)
                self.assertGreaterEqual(right, tip + 0.20 + 2.50)

    def test_manual_lcd_assembly(self):
        fp = footprint('J2')
        self.assertIn('exclude_from_pos_files', re.search(r'\(attr ([^)]*)\)', fp)[1])
        for index in range(18):
            self.assertNotIn('F.Paste', block(fp, fp.index(f'(pad "{index + 1}" ')))

    def test_backlight_current_limiter(self):
        self.assertIn('"30R 1% 0.5W"', footprint('R30'))


class Fabrication(unittest.TestCase):
    def test_usakro_switch_has_three_plated_slots(self):
        sw = footprint('SW2')
        self.assertEqual(sw.count('(drill oval 1.9 0.8)'), 3)
        for pin, x in enumerate((-3, 0, 3), 1):
            pad = block(sw, sw.index(f'(pad "{pin}" thru_hole'))
            self.assertIn(f'(at {x} 0)', pad)
            self.assertIn('(drill oval 1.9 0.8)', pad)

    def test_drills_clear_stencil_and_membrane_contacts(self):
        # Include hole edges, both board faces, and the four component drills in U4.
        # All paste pads on this board are axis-aligned. A bounding rectangle also
        # protects rounded corners. J4's four intentional pin-in-paste slots are separate.
        holes, pads = [], []
        self.assertEqual(footprint('U4').count('(drill 0.3)'), 4)
        for m in re.finditer(r'\n\t\(via\s', BOARD):
            via = block(BOARD, m.start() + 2)
            x, y = map(float, re.search(r'\(at ([^)]+)\)', via)[1].split())
            holes.append((x, y, float(re.search(r'\(drill ([^)]+)\)', via)[1]) / 2))
        for m in re.finditer(r'\n\t\(footprint "', BOARD):
            fp = block(BOARD, m.start() + 2)
            ref = re.search(r'\(property "Reference" "([^"]+)"', fp)[1]
            x, y, *rot = map(float, re.search(r'\n\t\t\(at ([^)]+)\)', fp)[1].split())
            for p in re.finditer(r'\n\t\t\(pad ', fp):
                pad = block(fp, p.start() + 3)
                u, v, *angle = map(float, re.search(r'\(at ([^)]+)\)', pad)[1].split())
                self.assertEqual(sum(rot) % 90, 0, ref)
                for _ in range(int(sum(rot) % 360 / 90)):
                    u, v = v, -u
                if ref == 'U4' and '(drill 0.3)' in pad:
                    holes.append((x + u, y + v, 0.15))
                contact = 'Conductive_Pad' in fp
                if not contact and '.Paste"' not in pad:
                    continue
                w, h = map(float, re.search(r'\(size ([^)]+)\)', pad)[1].split())
                self.assertEqual(sum(angle) % 90, 0, ref)
                if sum(angle) % 180:
                    w, h = h, w
                pads.append((ref, x + u, y + v, w / 2, h / 2))
        self.assertGreater(len(holes), 300)
        u4 = [(a, b) for ref, _, _, a, b in pads if ref == 'U4']
        self.assertEqual(len(u4), 29)  # 24 leads plus five thermal windows
        self.assertAlmostEqual(sum(4*a*b for a, b in u4 if min(a, b) > 0.2), 4.08)
        self.assertEqual(len({ref for ref, *_ in pads}), 77)
        hits = [(ref, x, y) for ref, cx, cy, a, b in pads for x, y, radius in holes
                if max(abs(x - cx) - a, 0)**2 + max(abs(y - cy) - b, 0)**2 < radius**2]
        self.assertEqual(hits, [])

    def test_charge_stops_inside_the_sensor_limits(self):
        # BQ25616 section 8.5, hot/cold variant. Even with 1% divider
        # variation, stop before a 103AT reaches 0 or 45 degrees C.
        def kohms(ref):
            fp = footprint(ref)
            self.assertIn('(property "Tolerance" "1%"', fp)
            return float(re.search(r'\(property "Value" "([0-9.]+)k"', fp)[1])

        top, bottom = kohms('R34'), kohms('R35')
        for error_top in (0.99, 1.01):
            for error_bottom in (0.99, 1.01):
                def fraction(sensor):
                    lower = 1 / (1 / sensor + 1 / (bottom * error_bottom))
                    return lower / (lower + top * error_top)

                self.assertGreater(fraction(26), 0.742)  # cold, with sensor margin
                self.assertLess(fraction(5.2), 0.4425)   # hot, with sensor margin
                self.assertLess(fraction(10), 0.71)
                self.assertGreater(fraction(10), 0.4655)

    def test_boost_has_no_track_under_it(self):
        # TI TPS61023 section 10.1. Keep the opposite face free for the ground plane.
        x, y = map(float, re.search(r'\n\t\t\(at (\S+) (\S+) ', footprint('U5')).groups())
        for m in re.finditer(r'\n\t\(segment\s', BOARD):
            s = block(BOARD, m.start() + 2)
            if '(layer "F.Cu")' not in s:
                continue
            ax, ay, bx, by, w = map(float, re.search(
                r'\(start (\S+) ([^)]+)\)\s*\(end (\S+) ([^)]+)\)\s*\(width ([^)]+)\)', s).groups())
            dx, dy = bx - ax, by - ay
            t = max(0, min(1, ((x - ax) * dx + (y - ay) * dy) / (dx*dx + dy*dy)))
            distance = ((x - ax - t*dx)**2 + (y - ay - t*dy)**2)**0.5
            self.assertGreaterEqual(distance - w / 2, 1.25, s)


class BatteryStandIn(unittest.TestCase):
    def setUp(self):
        self.fp = footprint('BT1')

    def test_is_board_only_and_left_out_of_bom_and_placement(self):
        attr = re.search(r'\(attr ([^)]*)\)', self.fp).group(1).split()
        for flag in ('board_only', 'exclude_from_bom', 'exclude_from_pos_files'):
            self.assertIn(flag, attr)

    def test_has_no_pads(self):
        self.assertNotIn('(pad ', self.fp)

    def test_sits_on_the_back_in_the_middle_of_the_free_block(self):
        # spec 022: the free block is x 112 to 179, y 28 to 87.
        self.assertIn('(layer "B.Cu")', self.fp)
        at = re.search(r'\n\t\t\(at ([-0-9.]+) ([-0-9.]+)', self.fp)
        self.assertEqual((float(at.group(1)), float(at.group(2))), (145.5, 57.5))


if __name__ == '__main__':
    unittest.main()
