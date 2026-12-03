"""Write the shop BOM from KiCad's grouped schematic BOM and two-sided SMT placements."""

import argparse
import csv
import sys
from pathlib import Path


def read_rows(path):
    with path.open(newline='') as source:
        return list(csv.DictReader(source))


def assembly_rows(schematic, positions):
    rows = [row for row in schematic if row['Assembly'] == 'SMT']
    parts = {}
    for row in rows:
        refs = row['Reference'].split(',')
        if len(refs) != int(row['Quantity']) or not row['Manufacturer'] or not row['MPN']:
            raise ValueError(f"Check the quantity, manufacturer, and MPN for {row['Reference']}")
        for ref in refs:
            if ref in parts:
                raise ValueError(f'Duplicate schematic reference {ref}')
            parts[ref] = row
    placed = {row['Ref'] for row in positions}
    if len(placed) != len(positions):
        raise ValueError('Duplicate placement reference')
    if not parts or placed != parts.keys():
        raise ValueError(f'Placement mismatch: schematic only {sorted(parts.keys() - placed)}, '
                         f'layout only {sorted(placed - parts.keys())}')
    for pos in positions:
        row = parts[pos['Ref']]
        if row['Footprint'].split(':')[-1] != pos['Package'] or row['Value'] != pos['Val']:
            raise ValueError(f"Footprint or value differs for {pos['Ref']}")
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('schematic', type=Path)
    parser.add_argument('positions', type=Path)
    args = parser.parse_args()
    try:
        rows = assembly_rows(read_rows(args.schematic), read_rows(args.positions))
    except (KeyError, ValueError) as error:
        parser.exit(1, f'{error}\n')
    writer = csv.DictWriter(sys.stdout, fieldnames=rows[0], quoting=csv.QUOTE_ALL, lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)


if __name__ == '__main__':
    main()
