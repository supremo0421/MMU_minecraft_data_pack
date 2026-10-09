"""Walkability audit: BFS a player (1 x 2 blocks) from the boarding pad through doors, stairs, ladders and the lift.
Reports rooms with no reachable standing cell, plus lighting coverage per room."""
import collections, sys
from core import AIR

PASS_NAMES = ('carpet', 'wall_sign', '_sign', 'button', 'ladder', 'wheat', 'carrots', 'potatoes', 'beetroots',
              'water', 'sf_door_leaf', 'light_node', 'lift_call_button', 'iron_chain', 'end_rod', 'heavy_core_x')
LOW_STEP = ('stairs', '_slab', 'farmland', 'carpet')
LIGHT_BLOCKS = ('sea_lantern', 'shroomlight', 'sf_light_panel', 'sf_light_strip_tile', 'sf_tech_column', 'copper_bulb[lit=true',
                'magma_block', 'end_rod', 'sea_pickle', 'sf_console', 'sf_screen', 'glowstone')


def audit(S, lift_stops, lift_xz, starts, extra_links=()):
    reserved = S.reserved

    def passable(x, y, z):
        if not S.inside(x, y, z):
            return y >= S.H
        s = S.get(x, y, z)
        if s == AIR:
            return True
        n = s.split('[')[0]
        if 'slab' in n and 'type=bottom' in s:
            return False
        return any(p in n for p in PASS_NAMES)

    def solid(x, y, z):
        if not S.inside(x, y, z):
            return y < 0
        return not passable(x, y, z)

    lamp_cells = set()
    from shipdefs import lamp_cells as lc
    for l in S.lamps:
        for c in lc(l['kind'], tuple(l['pos']), l['facing'], l['ceiling']):
            lamp_cells.add(c)

    def free(x, y, z):
        return passable(x, y, z) and (x, y, z) not in lamp_cells

    def stand(x, y, z):
        return free(x, y, z) and free(x, y + 1, z) and (solid(x, y - 1, z) or (x, y - 1, z) in virtual)

    virtual = set()
    xs, zs = lift_xz
    for _, ys in lift_stops:
        for x in range(xs[0], xs[1] + 1):
            for z in range(zs[0], zs[1] + 1):
                virtual.add((x, ys, z))

    seen = set()
    q = collections.deque()
    for s in starts:
        if stand(*s):
            seen.add(s); q.append(s)
    lift_cells = {(x, ys + 1, z) for _, ys in lift_stops for x in range(xs[0], xs[1] + 1) for z in range(zs[0], zs[1] + 1)}
    while q:
        x, y, z = q.popleft()
        nbrs = []
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, nz = x + dx, z + dz
            for dy in (0, 1, -1, -2, -3):
                ny = y + dy
                if dy == 1 and not free(x, y + 2, z):
                    continue
                if dy < 0 and not all(free(nx, y + k, nz) for k in range(dy, 2)):
                    continue
                if stand(nx, ny, nz):
                    nbrs.append((nx, ny, nz)); break
        s = S.get(x, y, z)
        if s and 'ladder' in s:
            for dy in (1, -1):
                if free(x, y + dy, z) and free(x, y + dy + 1, z):
                    nbrs.append((x, y + dy, z))
        if (x, y, z) in lift_cells:
            nbrs.extend(c for c in lift_cells if stand(*c) or c[1] - 1 in [ys for _, ys in lift_stops])
        for a, b in extra_links:
            if (x, y, z) == a:
                nbrs.append(b)
            if (x, y, z) == b:
                nbrs.append(a)
        for n in nbrs:
            if n not in seen and (stand(*n) or n in lift_cells):
                seen.add(n); q.append(n)
    report = []
    for rid, r in S.rooms.items():
        if not r:
            continue
        x0, y0, z0, x1, y1, z1 = r['box']
        cells = [(x, y, z) for (x, y, z) in seen if x0 <= x <= x1 and z0 <= z <= z1 and y0 <= y <= y1]
        lit = any(any(k in (S.get(x, y, z) or '') for k in LIGHT_BLOCKS)
                  for x in range(x0, x1 + 1) for y in range(y0 - 1, y1 + 2) for z in range(z0, z1 + 1))
        lit = lit or any(x0 - 1 <= l['pos'][0] <= x1 + 1 and z0 - 1 <= l['pos'][2] <= z1 + 1 and y0 - 1 <= l['pos'][1] <= y1 + 1 for l in S.lamps)
        report.append((r['deck'], r['name'], len(cells), lit))
    return seen, report


if __name__ == '__main__':
    pass
