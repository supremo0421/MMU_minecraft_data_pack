import sys
sys.path.insert(0,'/home/claude/shipgen')
from PIL import Image
import render
BG=render.BG
W=1100
def load(p, w=None, crop=None):
    im=Image.open(p).convert('RGB')
    if crop: im=im.crop(crop)
    if w and im.width!=w:
        im=im.resize((w,int(im.height*w/im.width)), Image.LANCZOS if im.width>w else Image.NEAREST)
    return im
ext=Image.open('/tmp/claude-0/ext.png')
parts=[('통유리 캐노피 (선수 좌현 쪽에서)', load('/tmp/claude-0/canopy_iso.png', W, (600,360,1200,850))),
       ('좌현 측면 — 유리 아래 어두운 띠', load('/tmp/claude-0/ext.png', W, (0,105,560,345))),
       ('A 데크 입체 단면 — 전망 라운지·함교를 감싸는 유리', load('/tmp/claude-0/cut_A.png', W, (180,220,1000,800))),
       ('', load('/tmp/claude-0/plan_A.png', W))]
c=render.sheet(parts, 'MMU 탐사선 — 2차안: 통유리 + 곡선 유리 캐노피', '/tmp/claude-0/review_v2.png')
c.convert('RGB').save('/home/claude/shipgen/MMU_design_v2.jpg', quality=88)
print(c.size)
