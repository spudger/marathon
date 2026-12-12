"""Tests for models.py. They need CadQuery, so run them through uv:

    uv run --no-project --python 3.12 --with cadquery==2.5.2 python -m unittest discover -s tools/render/tests -p 'test_models.py'

Each model is read back from the STEP file it writes, so the tests check the file KiCad loads.
Expected sizes come from the datasheets, the footprints and the specs, as each test says.
"""

import re
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import cadquery as cq

import models

TMP = tempfile.TemporaryDirectory()
OUT = Path(TMP.name)
models.write_all(OUT)


def tearDownModule():
    TMP.cleanup()


def shape(name):
    """Every solid in the file, as one compound."""
    wp = cq.importers.importStep(str(OUT / name))
    return cq.Compound.makeCompound([s for v in wp.vals() for s in v.Solids()])


def size(name):
    bb = shape(name).BoundingBox()
    return bb, (round(bb.xlen, 2), round(bb.ylen, 2), round(bb.zlen, 2))


def inside(compound, x, y, z):
    return any(s.isInside(cq.Vector(x, y, z)) for s in compound.Solids())


class Files(unittest.TestCase):
    def test_writes_one_step_file_per_stand_in(self):
        self.assertEqual(sorted(p.name for p in OUT.iterdir()), [
            'Battery_LiPo_105063_StandIn.step',
            'LCD_3.2in_ILI9341_StandIn.step',
            'RaspberryPi_Zero_2W_StandIn.step',
            'SS12F15_G5_StandIn.step',
            'SW_Alps_SKSCLDE010_StandIn.step',
            'SW_Alps_SKTHACE010_StandIn.step',
        ])

    def test_each_file_keeps_its_part_colors(self):
        # KiCad renders a STEP model in the colors the file carries; without them every part is
        # the same grey. The Pi has a green board, gold pins, and metal standoffs.
        text = (OUT / 'RaspberryPi_Zero_2W_StandIn.step').read_text()
        colors = {tuple(round(float(v), 2) for v in m)
                  for m in re.findall(r"COLOUR_RGB\('[^']*',([-0-9.Ee]+),([-0-9.Ee]+),([-0-9.Ee]+)\)",
                                      text.replace('\n', '').replace(' ', ''))}
        self.assertIn((0.08, 0.42, 0.2), colors)
        self.assertIn((0.85, 0.65, 0.2), colors)
        self.assertIn((0.55, 0.56, 0.58), colors)


class Switches(unittest.TestCase):
    def test_top_push_switch_is_3_5_by_3_2_by_1_8(self):
        # Alps SKTHACE010, as the footprint's description quotes it.
        bb, dims = size('SW_Alps_SKTHACE010_StandIn.step')
        self.assertEqual(dims[2], 1.8)
        self.assertEqual((round(bb.zmin, 2)), 0)
        # The body is 3.5 x 3.2; only the terminals reach past it, to the pads' outer edge.
        body = shape('SW_Alps_SKTHACE010_StandIn.step')
        self.assertTrue(inside(body, 1.7, 1.55, 0.5))
        self.assertFalse(inside(body, 0, 1.7, 0.5))

    def test_side_push_switch_is_1_25_tall_with_its_plunger_toward_minus_y(self):
        # Alps SKSCLDE010: 3.5 x 3.55 x 1.25. The footprint puts the plunger at footprint +y,
        # which is model -y, since KiCad models are y-up.
        bb, dims = size('SW_Alps_SKSCLDE010_StandIn.step')
        self.assertEqual(dims[2], 1.25)
        self.assertAlmostEqual(bb.ymin, -2.10, places=2)
        self.assertAlmostEqual(bb.ymax, 1.45, places=2)

    def test_slide_switch_fills_its_19_5_by_5_6_outline(self):
        # SS12F15_G5_THT footprint: 19.5 x 5.6 mm outline.
        bb, dims = size('SS12F15_G5_StandIn.step')
        self.assertEqual(dims[:2], (19.5, 5.6))

    def test_slide_switch_actuator_stands_5_mm_above_its_body(self):
        # G5 is the 5 mm actuator. USAKRO measures 5 mm to the top of the plate.
        sw = shape('SS12F15_G5_StandIn.step')
        self.assertAlmostEqual(sw.BoundingBox().zmax, 5.0 + 5.0, places=2)
        self.assertTrue(inside(sw, 1.49, 1.49, 8.6))


class Lcd(unittest.TestCase):
    def test_non_touch_panel_and_asymmetric_active_area(self):
        # The STP0320A1 drawing gives the panel and active area in portrait. In J2's frame
        # the drawing places the flat-fold contact midpoint 16.66 mm from the short edge.
        lcd = shape('LCD_3.2in_ILI9341_StandIn.step')
        panel = [s for s in lcd.Solids() if s.BoundingBox().zmin >= 0.499]
        bb = cq.Compound.makeCompound(panel).BoundingBox()
        for value, expected in zip((bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zlen),
                                   (-27.66, 26.34, -16.66, 60.74, 1.0, 2.4)):
            self.assertAlmostEqual(value, expected, places=2)
        active = min(panel, key=lambda s: s.BoundingBox().zlen).BoundingBox()
        for value, expected in zip((active.xmin, active.xmax, active.ymin, active.ymax),
                                   (-24.96, 23.64, -7.41, 57.39)):
            self.assertAlmostEqual(value, expected, places=2)

    def test_flex_leaves_short_edge_and_reaches_the_pad_row(self):
        lcd = shape('LCD_3.2in_ILI9341_StandIn.step')
        self.assertTrue(inside(lcd, 0, -16.7, 0.4))
        for x in (-6.8, 6.8):
            self.assertTrue(inside(lcd, x, -1.0, 0.08))
            self.assertFalse(inside(lcd, x, 0.5, 0.08))
        self.assertFalse(inside(lcd, 0, -8, -0.1))

    def test_clears_the_trimmed_header_pins(self):
        lcd = shape('LCD_3.2in_ILI9341_StandIn.step')
        # Board point (80,32) over the header, in the rotated J2 model frame.
        self.assertFalse(inside(lcd, 19.34, 42.04, 0.45))
        self.assertFalse(inside(lcd, 19.34, 42.04, 0.95))
        self.assertTrue(inside(lcd, 19.34, 42.04, 1.05))


class Pi(unittest.TestCase):
    def setUp(self):
        self.pi = shape('RaspberryPi_Zero_2W_StandIn.step')

    def test_stack_is_about_10_mm_deep(self):
        # spec 022: the Pi on 5 mm standoffs is about 10.0 mm deep, 9.7 to 10.4 mm.
        bb = self.pi.BoundingBox()
        self.assertGreaterEqual(bb.zmax, 9.7)
        self.assertLessEqual(bb.zmax, 10.4)

    def test_header_pins_are_trimmed_to_0_3_mm_on_the_front(self):
        # Spec 027: the pins that come through the main board's front are trimmed to 0.3 mm.
        # The front is model z -1.0 (a 1.0 mm board), so they end at -1.3.
        self.assertTrue(inside(self.pi, 0, 0, -1.29))
        self.assertFalse(inside(self.pi, 0, 0, -1.31))

    def test_board_holes_line_up_with_the_footprint_holes(self):
        # Footprint holes at (-1.27, -4.87), (-1.27, 53.13), (21.73, -4.87), (21.73, 53.13) in
        # the model frame. The screw head is 5 mm across and stands 0.6 mm above each board.
        for x, y in ((-1.27, -4.87), (-1.27, 53.13), (21.73, -4.87), (21.73, 53.13)):
            with self.subTest(x=x, y=y):
                self.assertTrue(inside(self.pi, x, y, 5.5))
                for height in (-1.59, 6.79):
                    self.assertTrue(inside(self.pi, x + 2.49, y, height))
                    self.assertFalse(inside(self.pi, x + 2.51, y, height))
                self.assertTrue(inside(self.pi, x + 2.5, y + (2.5 if y < 0 else -2.5), 5.5))

    def test_standoffs_fill_the_gap_at_each_hole(self):
        for x, y in ((-1.27, -4.87), (21.73, 53.13)):
            with self.subTest(x=x, y=y):
                self.assertTrue(inside(self.pi, x + 1.8, y, 2.5))

    def test_mini_hdmi_is_12_4_mm_from_the_sd_end(self):
        # Raspberry Pi Zero 2 W mechanical drawing: mini-HDMI centre 12.4 mm from the left edge.
        # The left (SD) edge is model y -8.47, the port edge is model x 25.33.
        self.assertTrue(inside(self.pi, 23.5, -8.47 + 12.4, 7.5))
        self.assertFalse(inside(self.pi, 23.5, -8.47 + 26.0, 7.5))


class Battery(unittest.TestCase):
    def test_is_the_63_by_50_by_10_cell(self):
        # bom/README.md: provisional pick Bihuade 105063, 10 x 50 x 63 mm, 63 along the board.
        _, dims = size('Battery_LiPo_105063_StandIn.step')
        self.assertEqual(dims, (63.0, 50.0, 10.0))


if __name__ == '__main__':
    unittest.main()
