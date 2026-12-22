"""Badan penuh, 6 tangan, dan pose berdiri. Kanvas 1400x2050, pusat x=700."""
import os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from head import *
from faces import EY, BR, MO, expr
W,H=1400,2050
SHIRTC,SHORT,SANDAL='#322A28','#3B4252','#8A5A3B'
def capsule(p0,p1,r0,r1):
    p0,p1=np.array(p0,float),np.array(p1,float); d=p1-p0; L=np.hypot(*d); u=d/L; n=np.array([-u[1],u[0]])
    a,b,c,e=p0+n*r0,p1+n*r1,p1-n*r1,p0-n*r0
    f=lambda p:f'{p[0]:.1f} {p[1]:.1f}'
    return f'M{f(a)} L{f(b)} A{r1} {r1} 0 0 0 {f(c)} L{f(e)} A{r0} {r0} 0 0 0 {f(a)}Z'
def union(parts,w=6):
    """Gabungan bentuk dengan satu garis luar: parts = [(d, warna)]."""
    return ''.join(P(d,LINE,LINE,w*2) for d,_ in parts)+''.join(P(d,c) for d,c in parts)
# ---------- tangan: pergelangan di (0,0), ke arah +y; s=+1 sisi kanan gambar ----------
def seg(a,b,r=15,r2=13): return (capsule(a,b,r,r2),SK)
def crease(d): return P(d,stroke=LINE,w=4)
def fist(): return [('M-36 -4 C-52 22 -50 68 -32 90 C-10 104 22 102 38 86 C52 62 50 22 36 -4Z',SK)]
def h_santai():
    fingers=[seg((x,55),(x*1.12,112-abs(x)*.5),13,11) for x in (-24,-4,17,35)]
    return union([('M-34 -4 C-46 20 -44 55 -34 70 L42 70 C48 50 46 18 34 -4Z',SK),seg((-32,22),(-48,66),15,11)]+fingers)+crease('M-14 66 L-16 90 M6 68 L7 94 M25 66 L28 88')
def h_nunjuk():
    return union(fist()+[seg((26,60),(34,158),17,13)])+crease('M-28 58 C-12 66 4 66 16 60 M-26 78 C-12 84 2 84 14 78 M-30 30 C-10 40 6 44 14 56')
def h_jempol():   # tegak: pergelangan di bawah
    f=[seg((-30,y),(40,y),15,15) for y in (-20,-46,-72)]+[seg((-30,-96),(34,-96),15,14)]
    return union([('M-40 6 L34 6 L40 -100 L-40 -100Z',SK),seg((-30,-86),(-24,-168),19,15)]+f)+crease('M-12 -33 L42 -33 M-12 -59 L42 -59 M-12 -84 L40 -84')
def h_cangkir():
    mug=union([('M-70 -135 L48 -135 L40 -10 C20 4 -44 4 -62 -10Z','#F47B2A')])
    kuping=P('M46 -112 C96 -112 92 -40 42 -42',stroke=LINE,w=30)+P('M46 -112 C96 -112 92 -40 42 -42',stroke='#F47B2A',w=18)
    uap=P('M-36 -160 C-56 -185 -16 -200 -36 -228 M8 -160 C-12 -185 28 -200 8 -228',stroke='#C9BBA8',w=8)
    jari=union([seg((62,y),(-22,y),13,13) for y in (-72,-46,-20)]+[('M36 -86 L74 -80 L58 4 L14 6Z',SK)],5)
    return uap+kuping+mug+P('M-70 -135 L48 -135',stroke=LINE,w=12)+jari
def h_hp():
    hp=union([('M-58 -190 H44 Q58 -190 58 -176 V-6 Q58 8 44 8 H-58 Q-72 8 -72 -6 V-176 Q-72 -190 -58 -190Z','#23272E')])
    layar=P('M-52 -168 H38 V-22 H-52Z','#8FC7FF')+P('M-20 -180 H8',stroke='#666',w=6)
    jari=union([seg((66,y),(30,y+4),13,12) for y in (-96,-68,-40)]+[seg((-70,-20),(-28,-50),18,14),('M-60 -4 C-20 34 40 34 66 -10 L66 -44 L30 4Z',SK)],5)
    return hp+layar+jari
def h_garuk():
    fingers=[union([seg((x,55),(x*1.1,98),13,11),seg((x*1.1,98),(x*.7,116),11,10)],4) for x in (-24,-4,17,35)]
    return union([('M-34 -4 C-46 20 -44 55 -34 70 L42 70 C48 50 46 18 34 -4Z',SK),seg((-32,22),(-52,60),15,11)])+''.join(fingers)
HANDS={'santai':h_santai,'nunjuk':h_nunjuk,'jempol':h_jempol,'cangkir':h_cangkir,'hp':h_hp,'garuk':h_garuk}
# ---------- lengan: a = sudut lengan atas, b = lengan bawah (0 = lurus ke bawah, + = menjauhi badan) ----------
def sleeve(s,p0,p1):
    d=p1-p0; u=d/np.hypot(*d); n=np.array([u[1],-u[0]])*s   # n menuju sisi luar
    top=p0+np.array([-s*40,-58.]); o1=p0+n*74-u*5; o2=p1+n*64; i2=p1-n*64; i1=p0-n*62+u*40
    f=lambda p:f'{p[0]:.1f} {p[1]:.1f}'
    luar=f'M{f(top)} Q{f(o1+np.array([0,-48.]))} {f(o1+u*30)} L{f(o2)}'
    return (P(luar+f' L{f(i2)} L{f(i1)} L{f(top)}Z',SHIRTC)+P(luar,stroke=LINE,w=12)
            +P(f'M{f(o2)} L{f(i2)} L{f(p1-n*55-u*85)}',stroke=LINE,w=9))
def arm(s,a,b,hand='santai',rot=None):
    sh=np.array([700+s*232,590.]); v=lambda d,L:np.array([s*np.sin(np.radians(d)),np.cos(np.radians(d))])*L
    el=sh+v(a,285); wr=el+v(b,255)
    o=union([(capsule(sh+v(a,165),el,57,50),SK)])+union([(capsule(el,wr,52,34),SK)])
    o+=sleeve(s,sh,sh+v(a,185))
    r=-s*b if rot is None else rot
    o+=f'<g transform="translate({wr[0]:.1f} {wr[1]:.1f}) rotate({r:.1f}) scale({s} 1)">{HANDS[hand]()}</g>'
    sil=[capsule(sh,el,82,52),capsule(el,wr,54,40),capsule(wr,wr+v(b,80) if rot is None else wr+np.array([0,-110.]),48,48)]
    return o,sil
TORSO='M620 455 C540 480 450 505 420 560 C395 640 440 720 448 830 C440 950 420 1030 435 1180 C560 1215 840 1215 965 1180 C980 1030 960 950 952 830 C960 720 1005 640 980 560 C950 505 860 480 780 455 C750 525 650 525 620 455Z'
PANTS='M440 1150 C560 1185 840 1185 960 1150 L948 1500 C890 1515 800 1515 742 1500 L706 1310 L694 1310 L658 1500 C600 1515 510 1515 452 1500Z'
def leg(s):
    k=np.array([700+s*142,1490.]); f=np.array([700+s*152,1880.])
    kulit=union([(capsule(k,f,70,40),SK)])
    kaki=union([(f'M{f[0]-52} {f[1]-20} C{f[0]-70} {f[1]+50} {f[0]-50} {f[1]+84} {f[0]+s*10} {f[1]+84} C{f[0]+70} {f[1]+84} {f[0]+74} {f[1]+40} {f[0]+50} {f[1]-20}Z',SK)])
    sendal=union([(f'M{f[0]-74} {f[1]+68} C{f[0]-60} {f[1]+118} {f[0]+60} {f[1]+118} {f[0]+76} {f[1]+68} C{f[0]+30} {f[1]+84} {f[0]-30} {f[1]+84} {f[0]-74} {f[1]+68}Z',SANDAL)])
    tali=P(f'M{f[0]-52} {f[1]+40} L{f[0]-s*16} {f[1]+72} L{f[0]+52} {f[1]+40}',stroke=LINE,w=14)
    return kulit+kaki+tali+sendal,[capsule(k,f,72,44),capsule(f+np.array([0,30.]),f+np.array([0,60.]),74,74)]
HEADT='translate(700 28) scale(.39) translate(-620 -8)'
def kepala(e,b,m):
    R='rotate(11 590 700)'
    putih=''.join(P(d,'#fff','#fff',84) for d in [hair,face,neck,earL,earR])
    isi=neckL+G('telinga',ears)+faceL+beard+e+nose+m+must+b+hairL
    return f'<g transform="{HEADT}"><g transform="{R}">{putih}</g></g>', f'<g transform="{HEADT}"><g transform="{R}">{isi}</g></g>'
POSES={ # (lengan kiri gambar, lengan kanan gambar, ekspresi)
 'berdiri':((10,3),(10,3),'netral'),
 'nunjuk':((10,3),(15,140,'nunjuk'),'senyum'),
 'jempol':((10,3),(22,148,'jempol',0),'senyum'),
 'pegang cangkir':((10,3),(16,-72,'cangkir',0),'netral'),
 'main HP':((10,3),(14,-70,'hp',0),'pasrah'),
 'garuk kepala':((10,3),(118,230,'garuk'),'bingung'),
}
def figure(pose='berdiri',face_parts=None,bg='#FCF7EF'):
    L,R,ex=POSES[pose]
    e,b,m=face_parts or expr[ex]
    al,sl=arm(-1,*L); ar,sr=arm(1,*R); ll,s1=leg(-1); lr,s2=leg(1)
    hw,hd=kepala(e,b,m)
    sil=sl+sr+s1+s2+[TORSO,PANTS]
    putih=''.join(P(d,'#fff','#fff',34) for d in sil)
    celana=union([(PANTS,SHORT)])+P('M700 1190 L700 1310 M470 1215 C500 1260 540 1270 575 1262 M930 1215 C900 1260 860 1270 825 1262',stroke=LINE,w=5)
    kaos=union([(TORSO,SHIRTC)])+P('M614 462 C648 545 752 545 786 462',stroke='#17110F',w=10)+P('M470 640 C486 690 488 730 474 770 M930 640 C914 690 912 730 926 770 M520 1040 C600 1075 800 1075 880 1040',stroke='#17110F',w=5)
    isi=ll+lr+celana+hd+kaos+al+ar
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
            +(f'<rect width="{W}" height="{H}" fill="{bg}"/>' if bg else '')+putih+hw+isi+'</svg>')
def tangan_svg(f):
    up=f in (h_jempol,h_cangkir,h_hp)
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="400" height="360" viewBox="-200 {-260 if up else -60} 400 360">{f()}</svg>'
def export(root):
    os.makedirs(os.path.join(root,'vektor/pose'),exist_ok=True); os.makedirs(os.path.join(root,'vektor/tangan'),exist_ok=True)
    for k in POSES: open(os.path.join(root,f"vektor/pose/bgz_pose_{k.replace(' ','-')}_v1.svg"),'w').write(figure(k,bg=None))
    for k,f in HANDS.items(): open(os.path.join(root,f'vektor/tangan/bgz_tangan_{k}_v1.svg'),'w').write(tangan_svg(f))
if __name__=='__main__': export(ROOT)
