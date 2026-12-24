from pathlib import Path
import os
GEN = Path(__file__).resolve().parent
import sys, time
T0=time.time()
exec((GEN / 'build_mmu.py').read_text(encoding='utf-8'))
print('built in', round(time.time()-T0,1), 's; palette', len(S.palette), 'lamps', len(S.lamps), 'doors', len(ENTRANCES), 'buttons', len(BUTTONS))
print('warnings', len(WARN))
for w in WARN[:40]: print(' ', w)
import render
OUT = Path(os.environ.get('MMU_PREVIEW_OUT', Path(os.environ.get('TEMP', '/tmp')) / 'mmu-preview'))
OUT.mkdir(parents=True, exist_ok=True)
what = sys.argv[1] if len(sys.argv) > 1 else 'all'
if what in ('all','ext'):
    parts = render.ortho_views(S, 5)
    render.sheet(parts, 'MMU 원래 외관 + 구현된 내부', f'{OUT}/ext.png')
    render.iso(S, 6, 35, 28).save(f'{OUT}/iso.png')
    render.iso(S, 6, 215, 28).save(f'{OUT}/iso2.png')
if what in ('all','plan'):
    for deck in ('C','B','A','T1','T2'):
        fl, cl = DECKS[deck]
        labs = [(x, z, t) for (d, x, z, t) in S.labels if d == deck]
        render.plan(S, fl, min(cl, 3), f'{DECK_LABEL[deck]} 데크 평면도 (바닥 y={fl})', 9, labs).save(f'{OUT}/plan_{deck}.png')
    render.section(S, 28, '단면 (좌현 객실 열, z=28)', 7).save(f'{OUT}/sec_p.png')
    render.section(S, 36, '단면 (중앙 통로, z=36)', 7).save(f'{OUT}/sec_c.png')
if what in ('all','cut'):
    for deck in ('C','B','A'):
        fl, cl = DECKS[deck]
        im = render.iso(S, 9, 30, 52, cut=[(1, fl + 4, S.H)])
        im.save(f'{OUT}/cut_{deck}.png')
