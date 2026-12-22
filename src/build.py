"""Bangun ulang semua SVG dan lembar pratinjau: python3 src/build.py"""
import os, sys, subprocess, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import head
from head import *
from faces import EY, BR, MO, expr, mouths
from PIL import Image, ImageDraw
def make(e,b,m):
    head.eyes, head.brows, head.mouth = e,b,m
    return head.svg(11)
def save(path,text):
    with open(os.path.join(ROOT,path),'w') as f: f.write(text)
tmp=tempfile.mkdtemp()
def render(text,out,w=None):
    p=os.path.join(tmp,'t.svg'); open(p,'w').write(text)
    subprocess.run(['rsvg-convert']+(['-w',str(w)] if w else [])+[p,'-o',out],check=True)
def sheet(items,out,title):
    W,H=700,815; s=Image.new('RGB',(W*4,H*2+90),'#FCF7EF'); d=ImageDraw.Draw(s); d.text((30,20),title,fill='black',font_size=48)
    for n,(label,parts) in enumerate(items):
        p=os.path.join(tmp,'c.png'); render(make(*parts),p,700); x,y=n%4*W,90+n//4*H
        s.paste(Image.open(p).convert('RGB'),(x,y)); d.text((x+W//2,y+775),label,fill='black',font_size=40,anchor='mm')
    s.save(os.path.join(ROOT,out))
M={k:(EY,BR,v) for k,v in mouths.items()}
for kind,items in [('ekspresi',expr),('mulut',M)]:
    for k,parts in items.items(): save(f"vektor/{kind}/bgz_{kind}_{k.replace('/','-')}_v1.svg",make(*parts))
save('vektor/kepala/bgz_kepala_tegak_v1.svg',make(EY,BR,MO))
render(make(EY,BR,MO),os.path.join(ROOT,'preview/bgz_kepala_tegak_v1.png'))
sheet(list(expr.items()),'preview/bgz_ekspresi_v1.png','8 EKSPRESI')
sheet(list(M.items()),'preview/bgz_mulut_v1.png','8 BENTUK MULUT')
