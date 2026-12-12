"""The purchasing guide and shop CSV must identify the same part at each placement."""

import re
import unittest
import zipfile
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

    def test_shop_files_match_both_placement_sides(self):
        files = HERE.parent / 'fabrication'
        positions = read_rows(files / 'positions.csv')
        shop = read_rows(HERE / 'board-assembly.csv')
        self.assertEqual(assembly_rows(shop, positions), shop)
        self.assertEqual(len(positions), 69)
        with zipfile.ZipFile(files / 'marathon-gerbers.zip') as archive:
            self.assertIsNone(archive.testzip())
            self.assertCountEqual(archive.namelist(), [
                'marathon-F_Cu.gtl', 'marathon-B_Cu.gbl', 'marathon-Edge_Cuts.gm1',
                'marathon-F_Paste.gtp', 'marathon-B_Paste.gbp',
                'marathon-F_Mask.gts', 'marathon-B_Mask.gbs',
                'marathon-f_silkscreen.gto', 'marathon-b_silkscreen.gbo',
                'marathon-PTH.drl', 'marathon-NPTH.drl',
            ])
            for side, count, layer in [('top', 6, 'F_Paste.gtp'), ('bottom', 63, 'B_Paste.gbp')]:
                refs = [row['Ref'] for row in positions if row['Side'] == side]
                self.assertEqual(len(refs), count)
                paste = archive.read('marathon-' + layer).decode()
                self.assertCountEqual(refs, set(re.findall(r'%TO[.]C,([^*]+)[*]%', paste)))
            plated = archive.read('marathon-PTH.drl').decode()
            self.assertEqual(plated.count('M15'), 7)  # J4 shield and SW2 terminals
            self.assertEqual(plated.count('Y-91.5\nM15'), 3)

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
