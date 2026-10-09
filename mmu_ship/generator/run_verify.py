exec(open('/home/claude/shipgen/build_mmu.py').read())
import verify
starts = [(x, 1, z) for x in range(41, 51) for z in (9, 10, 16, 17)] + [(30, 0, 20), (60, 0, 3)]
seen, rep = verify.audit(S, STOPS, (SX, SZ), starts)
bad = 0
for deck, name, n, lit in rep:
    flag = '' if n > 0 and lit else '  <-- ' + ('UNREACHABLE ' if n == 0 else '') + ('DARK' if not lit else '')
    if flag: bad += 1
    print(f'{deck:3} {name:14} reachable={n:4} lit={lit}{flag}')
print('problems:', bad, 'reached cells:', len(seen))
