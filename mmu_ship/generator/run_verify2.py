exec(open('/home/claude/shipgen/build_mmu.py').read())
import verify
starts = [(31, 8, 14)]
seen, rep = verify.audit(S, [], (SX, SZ), starts)
for deck, name, n, lit in rep:
    if n == 0: print('stairs-only unreachable:', deck, name)
print('reached', len(seen))
