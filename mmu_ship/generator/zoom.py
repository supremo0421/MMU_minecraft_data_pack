exec(open('/home/claude/shipgen/build_mmu.py').read())
import render
render.iso(S, 12, 40, 18, cut=[(0, 0, 62)]).save('/tmp/claude-0/canopy_iso.png')
