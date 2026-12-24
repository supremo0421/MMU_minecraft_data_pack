"""Builds the MMU blueprint, audits it and exports it into the RampDoor resources."""
from pathlib import Path
import os
GEN = Path(__file__).resolve().parent

import sys, json, os
sys.path.insert(0, str(GEN))
exec((GEN / 'build_mmu.py').read_text(encoding='utf-8'))
import verify, export
seen, rep = verify.audit(S, STOPS, (SX, SZ), [(x, 1, z) for x in range(91, 101) for z in (25, 26, 32, 33)])
bad = [r for r in rep if r[2] == 0 or not r[3]]
assert not WARN, WARN
from shipdefs import lamp_cells, panel_cells
for l in S.lamps:
    for c in lamp_cells(l['kind'], tuple(l['pos']), l['facing'], l['ceiling']):
        assert S.get(*c) == AIR, ('lamp cell occupied', l, c, S.get(*c))
for p in S.panels:
    for c in panel_cells(p['form'], tuple(p['pos']), p['facing']):
        assert S.get(*c) == AIR, ('panel cell occupied', p, c, S.get(*c))
assert not bad, bad
OUT = os.environ.get('MMU_OUT', str(GEN.parents[1] / 'RampDoor/src/main/resources/data/rampdoor/ships'))
os.makedirs(OUT, exist_ok=True)
manifest = {
    'format': 1,
    'id': 'mmu',
    'name': 'MMU 탐사선',
    'nameEn': 'MMU Exploration Ship',
    'size': [S.L, S.H, S.W],
    'anchor': [0, 0, ZC],
    'decks': [{'id': d, 'name': DECK_LABEL[d], 'floor': DECKS[d][0]} for d in ('G', 'C', 'B', 'A', 'T1', 'T2')],
    'rooms': [dict(name=r['name'], deck=r['deck'], box=list(r['box'])) for r in S.rooms.values() if r],
    'lamps': S.lamps,
    'panels': S.panels,
    'entrances': ENTRANCES,
    'lift': {'id': 'core', 'cabin': CABIN, 'stops': [{'id': s, 'y': y} for s, y in STOPS], 'start': 'C', 'buttons': BUTTONS},
    'ramp': RAMP,
}
npal, nblocks = export.export(S, 'mmu', OUT, manifest)
print('exported palette', npal, 'blocks', nblocks, 'lamps', len(S.lamps), 'panels', len(S.panels), 'doors', len(ENTRANCES),
      'buttons', len(BUTTONS), 'ramp blocks', len(RAMP['blocks']))
print(os.path.getsize(OUT + '/mmu.nbt'), os.path.getsize(OUT + '/mmu.json'))
print('Reachable and lit rooms:', len(rep), '/', len(rep))
