"""Latar teras (tracing) dan properti jemuran. python3 src/properti.py"""
import cv2, numpy as np, re, tempfile, os, vtracer
INK='#1B100C'
def latar():
    a=cv2.imread('acuan/latar_teras_36c3167d.png',cv2.IMREAD_UNCHANGED)[...,:3]
    H,W=a.shape[:2]
    with tempfile.TemporaryDirectory() as t:
        cv2.imwrite(t+'/i.png',a)
        vtracer.convert_file(t+'/i.png',t+'/o.svg',vtracer.Config(filter_speckle=6,color_precision=7,layer_difference=8,path_precision=2))
        p=''.join(re.findall(r'<path[^>]*/>',open(t+'/o.svg').read()))
    os.makedirs('vektor/latar',exist_ok=True)
    open('vektor/latar/bgz_latar_teras_v1.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{p}</svg>')
S=f'stroke="{INK}" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"'
P=lambda d,f: f'<path d="{d}" fill="{f}" {S}/>'
def jepit(x,y): return f'<rect x="{x-6}" y="{y-14}" width="12" height="30" rx="3" fill="#E8A13A" {S}/>'
def kaos(x,y,c): return P(f'M{x} {y} L{x+36} {y} Q{x+55} {y+18} {x+74} {y} L{x+110} {y} L{x+132} {y+42} L{x+104} {y+56} L{x+104} {y+140} L{x+6} {y+140} L{x+6} {y+56} L{x-22} {y+42}Z',c)+jepit(x+14,y)+jepit(x+96,y)
def sarung(x,y): 
    g=''.join(f'<path d="M{x+k} {y} V{y+200}" stroke="#E9D9B8" stroke-width="7" opacity=".8"/>' for k in (28,62,96))
    g+=''.join(f'<path d="M{x} {y+k} H{x+124}" stroke="#E9D9B8" stroke-width="7" opacity=".8"/>' for k in (50,110,170))
    return f'<rect x="{x}" y="{y}" width="124" height="200" fill="#2F6F62"/>{g}<rect x="{x}" y="{y}" width="124" height="200" fill="none" {S}/>'+jepit(x+18,y)+jepit(x+106,y)
def handuk(x,y): return P(f'M{x} {y} H{x+90} V{y+165} H{x}Z','#F2C14E')+P(f'M{x} {y+128} H{x+90}','none')+jepit(x+15,y)+jepit(x+75,y)
def kaki(x,y): return P(f'M{x} {y} H{x+30} V{y+58} Q{x+66} {y+62} {x+56} {y+84} Q{x+40} {y+96} {x} {y+82}Z','#F4F1EC')+P(f'M{x} {y+18} H{x+30}','none')+jepit(x+15,y)
# kanvas jemuran 640 x 620, tali di y=80
TIANG=(f'<path d="M20 60 V600 M620 60 V600 M-10 600 H60 M590 600 H650" fill="none" stroke="{INK}" stroke-width="22" stroke-linecap="round"/>'
       f'<path d="M20 60 V600 M620 60 V600 M-10 600 H60 M590 600 H650" fill="none" stroke="#9AA5AD" stroke-width="12" stroke-linecap="round"/>'
       f'<path d="M20 80 Q320 112 620 80" fill="none" {S}/>')
BAJU=[kaos(62,90,'#4F9BD9'),handuk(214,96),sarung(330,96),kaos(488,89,'#D9534F'),kaki(172,94)]
def svg(body,w=680,h=640): return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="-20 0 {w} {h}">{body}</svg>'
if __name__=='__main__':
    latar(); os.makedirs('vektor/properti',exist_ok=True)
    open('vektor/properti/bgz_properti_jemuran_v1.svg','w').write(svg(TIANG+''.join(BAJU)))
