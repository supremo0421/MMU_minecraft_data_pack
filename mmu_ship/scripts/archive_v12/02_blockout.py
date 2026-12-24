"""Revision 02: external blockout refinement, no interiors."""
for module in ['03_hull.py','04_superstructure.py','05_engines.py','06_structural_ribs.py']:
    exec(compile((ROOT/'scripts'/module).read_text(encoding='utf-8'),module,'exec'))
