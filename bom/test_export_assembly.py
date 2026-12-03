"""The purchasing guide and shop CSV must identify the same part at each placement."""

import re
import unittest
from pathlib import Path

from export_assembly import assembly_rows, read_rows

HERE = Path(__file__).resolve().parent


class ShopBOM(unittest.TestCase):
    def test_purchasing_guide_matches_csv(self):
        shop = read_rows(HERE / 'board-assembly.csv')
        guide = (HERE / 'README.md').read_text().split('## Parts for home assembly')[0]
        purchases = {}
        for line in guide.splitlines():
            if not re.match(r'^\| [A-Z]+\d', line):
                continue
            refs, quantity, _, part, link = [field.strip() for field in line.strip('|').split('|')]
            refs = refs.split(', ')
            self.assertEqual(len(refs), int(quantity))
            lcsc = re.search(r'\[(C\d+)\]', link)
            for ref in refs:
                self.assertNotIn(ref, purchases)
                purchases[ref] = (part, lcsc[1] if lcsc else '')

        for row in shop:
            refs = row['Reference'].split(',')
            self.assertEqual(len(refs), int(row['Quantity']))
            self.assertEqual(row['Assembly'], 'SMT')
            for ref in refs:
                self.assertEqual(purchases.pop(ref), (f"{row['Manufacturer']} {row['MPN']}", row['LCSC']))
        self.assertFalse(purchases)

    def test_reject_inconsistent_exports(self):
        row = dict(Reference='R30', Quantity='1', Assembly='SMT', Value='30R',
                   Footprint='Resistor_SMD:R_1206', Manufacturer='Panasonic', MPN='ERJ-P08F30R0V')
        pos = dict(Ref='R30', Val='30R', Package='R_1206')
        for schematic, placements in [
            ([row], []), ([row], [pos, pos]), ([row], [pos, dict(pos, Ref='J2')]),
            ([row], [dict(pos, Package='R_0603')]), ([row], [dict(pos, Val='22R')]),
            ([dict(row, MPN='')], [pos]), ([dict(row, Quantity='2')], [pos]),
        ]:
            with self.subTest(schematic=schematic, placements=placements), self.assertRaises(ValueError):
                assembly_rows(schematic, placements)


if __name__ == '__main__':
    unittest.main()
