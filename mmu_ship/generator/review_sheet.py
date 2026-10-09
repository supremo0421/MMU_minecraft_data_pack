import sys
sys.path.insert(0,'/home/claude/shipgen')
from PIL import Image, ImageDraw
import render
BG=render.BG
def load(p, w=None):
    im=Image.open(p).convert('RGB')
    if w and im.width!=w:
        im=im.resize((w,int(im.height*w/im.width)), Image.LANCZOS)
    return im
W=1100
parts=[]
iso1=load('/tmp/claude-0/iso.png'); iso2=load('/tmp/claude-0/iso2.png')
h=max(iso1.height, iso2.height)
pair=Image.new('RGB',(iso1.width+iso2.width+20,h),BG); pair.paste(iso1,(0,0)); pair.paste(iso2,(iso1.width+20,0))
parts.append(('외형 (선수·좌현 / 선미·우현)', load(None,None) if False else pair.resize((W, int(pair.height*W/pair.width)), Image.LANCZOS)))
for d in ('C','B','A','T1'):
    parts.append(('', load(f'/tmp/claude-0/plan_{d}.png', W)))
parts.append(('B 데크 입체 단면', load('/tmp/claude-0/cut_B.png', W)))
parts.append(('A 데크 입체 단면', load('/tmp/claude-0/cut_A.png', W)))
parts.append(('', load('/tmp/claude-0/sec_c.png', W)))
canvas=render.sheet(parts, 'MMU 탐사선 — 내부 우선 1차 설계안 (104×46×41 블록)', '/tmp/claude-0/review_v1.png')
d=ImageDraw.Draw(canvas)
print(canvas.size)
