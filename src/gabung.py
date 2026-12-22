"""Badan hasil tracing (v2) + kepala vektor yang sudah disetujui."""
import sys,re,subprocess; sys.path.insert(0,'src')
import cv2,numpy as np
from faces import *
w,b,m=expr['netral']; R='rotate(11 590 700)'
isi=neckL+G('telinga',ears)+faceL+beard+w+nose+m+must+b+hairL
head=f'<g transform="{R}">{isi}</g>'
def bbox(body):
    open('/tmp/h.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="1400" height="1500" viewBox="-110 -110 1400 1500">{body}</svg>')
    subprocess.run(['rsvg-convert','/tmp/h.svg','-o','/tmp/h.png'],check=True)
    al=cv2.imread('/tmp/h.png',-1)[...,3]
    ys,xs=np.where(al>40); return xs.min()-110,ys.min()-110,xs.max()-110,ys.max()-110
# lebar telinga-ke-telinga dan puncak rambut disamakan dengan acuan (koordinat 2x)
x0,y0,x1,_=bbox(f'<g transform="{R}">{G("t",ears)+hairL+faceL}</g>')
S=(980-554)/(x1-x0); tx=767-S*(x0+x1)/2; ty=164-S*y0+62
part=lambda k: re.search(r'<svg[^>]*>(.*)</svg>',open(f'vektor/badan/bgz_badan_{k}_v2.svg').read(),re.S).group(1)
out=('<svg xmlns="http://www.w3.org/2000/svg" width="768" height="1376" viewBox="0 0 1536 2752">'
     '<path d="M640 600 L896 600 L902 770 L634 770Z" fill="#F9B885"/>'
     f'<g id="kepala" transform="translate({tx:.1f} {ty:.1f}) scale({S:.4f})">{head}</g>'
     +part('badan')+part('lengan-kiri')+part('lengan-kanan')+'</svg>')
open('vektor/badan/bgz_badan_kepala-disetujui_v2.svg','w').write(out)
