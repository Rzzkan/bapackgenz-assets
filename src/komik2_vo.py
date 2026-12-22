"""Komik v2 + voice over dan gerak mulut: python3 src/komik2_vo.py folder_suara hasil.mp4
folder_suara berisi 1.wav..9.wav (satu kalimat per panel, sudah disetel lewat src/suara_studio.py)."""
import os, sys, shutil, subprocess, tempfile, wave
import cv2, numpy as np
from PIL import ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wajah2 import BASE, EKS, eyes, mulut
from pose2 import POSE
from properti import TIANG, BAJU
FPS=30; W,H=1080,1920; INKS='#1B100C'; INK=(12,16,27)
FONT=ImageFont.truetype('font/ComicNeue-Bold.ttf',100)
F=os.path.expanduser('~/.fonts/ComicNeue-Bold.ttf')   # rsvg hanya membaca font terpasang
if not os.path.exists(F): os.makedirs(os.path.dirname(F),exist_ok=True); shutil.copy('font/ComicNeue-Bold.ttf',F)
def hexbgr(h): return (int(h[5:7],16),int(h[3:5],16),int(h[1:3],16))
def raster(body,w,h):
    with tempfile.TemporaryDirectory() as t:
        open(t+'/a.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}">{body}</svg>')
        subprocess.run(['rsvg-convert',t+'/a.svg','-o',t+'/a.png'],check=True)
        a=cv2.imread(t+'/a.png',cv2.IMREAD_UNCHANGED)
    if a.shape[2]==3: a=cv2.cvtColor(a,cv2.COLOR_BGR2BGRA)
    a[...,:3]=(a[...,:3].astype(np.uint16)*a[...,3:]//255).astype(np.uint8); return a
def over(d,s): return cv2.add(s[...,:3],cv2.multiply(d,cv2.merge([255-s[...,3]]*3),scale=1/255))
def geser(s,dx=0,dy=0,sc=1,ang=0,piv=None,size=None):
    w,h=size or (s.shape[1],s.shape[0]); piv=piv or (s.shape[1]/2,s.shape[0]/2)
    M=cv2.getRotationMatrix2D((float(piv[0]),float(piv[1])),ang,sc); M[0,2]+=dx; M[1,2]+=dy
    return cv2.warpAffine(s,M,(w,h),flags=cv2.INTER_LINEAR)
ease=lambda a:(lambda x:x*x*(3-2*x))(min(max(a,0),1))
# ---------- layout (satuan templat Aditya, 495x620) ----------
POLY=[[(18,17),(274,17),(274,153),(18,153)], [(290,17),(476,17),(476,153),(290,153)],
 [(18,167),(116,167),(193,303),(18,303)], [(135,167),(275,167),(352,303),(212,303)], [(294,167),(476,167),(476,303),(371,303)],
 [(18,317),(352,317),(275,452),(18,452)], [(371,317),(476,317),(476,452),(294,452)],
 [(18,465),(268,465),(193,601),(18,601)], [(287,465),(476,465),(476,601),(213,601)]]
BOX=[(min(x for x,y in p),min(y for x,y in p),max(x for x,y in p),max(y for x,y in p)) for p in POLY]
ZOOM=[min(1010/(x1-x0),1500/(y1-y0)) for x0,y0,x1,y1 in BOX]
UK=[(int(round((x1-x0)*z)),int(round((y1-y0)*z))) for (x0,y0,x1,y1),z in zip(BOX,ZOOM)]
CTR=[((x0+x1)/2,(y0+y1)/2) for x0,y0,x1,y1 in BOX]
# ---------- karakter ----------
_c={}
MULUT=[None]        # bentuk mulut saat bicara (None = mulut ekspresi)
def orang(n,eks,w,h,hx,hy,hw,kedip=False,cermin=False):
    """Lapisan kepala + badan seukuran panel; hx,hy = tengah kepala, hw = lebar kepala (px)."""
    key=(n,eks,w,h,hx,hy,hw,kedip,cermin,MULUT[0])
    if key not in _c:
        s=open(f'vektor/pose/bgz_pose_{n}_v2.svg').read()
        body=s[s.index('<clipPath id="bdn">'):s.rindex('</svg>')]
        mid,dist,_=POSE[n]; k=dist/278; f=hw/(883*2*k); ox,oy=hx-f*2*mid[0],hy-f*2*mid[1]
        e,b,m,x=EKS[eks]
        if kedip: e=eyes(mode='shut')
        m=MULUT[0] or m
        S=2*k*f
        head=f'<g transform="translate({hx-656*S:.2f} {hy-592*S:.2f}) scale({S:.5f})">{BASE}{b}{e}{mulut(m)}{x}</g>'
        fl=f'translate({2*mid[0]*2} 0) scale(-1 1)' if cermin else ''
        kep=raster(head,w,h)
        bad=raster(f'<g transform="translate({ox:.2f} {oy:.2f}) scale({f:.5f})"><g transform="{fl}">{body}</g></g>',w,h)
        yy,xx=np.mgrid[0:h,0:w].astype(np.float32); ax,ay=(xx-hx)/S+656,(yy-hy)/S+592
        med=(np.clip((np.hypot(ax-655,ay-520)-300)/170,0,1)**1.5*np.clip((520-ay)/130,0,1)).astype(np.float32)
        _c[key]=(kep,bad,xx,yy,med,(hx-S,hy+418*S),S)
    return _c[key]
def tampil(img,o,t,goyang=1.0,dx=0,dy=0):
    kep,bad,xx,yy,med,piv,S=o
    a=float(np.sin(t*9-1.2))*10*S*goyang; b=float(np.sin(t*14-1))*7*S*goyang
    k=cv2.remap(kep,xx-a*med,yy-b*med,cv2.INTER_LINEAR)        # ujung rambut menyusul
    k=geser(k,0,float(np.sin(t*7))*6*S*goyang,1,float(np.sin(t*5))*1.6*goyang,piv)
    lay=cv2.add(bad,cv2.multiply(k,cv2.merge([255-bad[...,3]]*4),scale=1/255))   # kepala di belakang badan
    return over(img,geser(lay,dx,dy) if dx or dy else lay)
# ---------- latar sederhana ----------
def polos(w,h,atas,bawah=None):
    a=np.array(hexbgr(atas),np.float32); b=np.array(hexbgr(bawah or atas),np.float32)
    u=np.linspace(0,1,h,dtype=np.float32)[:,None,None]
    return np.repeat((a*(1-u)+b*u).astype(np.uint8),w,1)
def bentuk(img,body): 
    key=('b',body,img.shape)
    if key not in _c: _c[key]=raster(body,img.shape[1],img.shape[0])
    return over(img,_c[key])
def lantai(w,h,y,c): return f'<path d="M-20 {y} H{w+20} V{h+20} H-20Z" fill="{c}" stroke="{INKS}" stroke-width="7"/>'
def rumah(x,y,s): return (f'<g transform="translate({x} {y}) scale({s})" stroke="{INKS}" stroke-width="6" stroke-linejoin="round">'
    '<rect x="30" y="100" width="340" height="190" fill="#FFF1D2"/><path d="M0 110 L60 20 H340 L400 110Z" fill="#E0763A"/>'
    '<rect x="80" y="150" width="80" height="140" fill="#A9602F"/><rect x="220" y="160" width="100" height="70" fill="#8A4B26"/></g>')
def matahari(x,y,r): 
    s=''.join(f'<path d="M{x+np.cos(a)*r*1.3:.0f} {y+np.sin(a)*r*1.3:.0f} L{x+np.cos(a)*r*1.75:.0f} {y+np.sin(a)*r*1.75:.0f}"/>' for a in np.arange(8)*np.pi/4)
    return f'<g stroke="#F59E1B" stroke-width="{r*.16:.0f}" stroke-linecap="round">{s}</g><circle cx="{x}" cy="{y}" r="{r}" fill="#FFD54A" stroke="{INKS}" stroke-width="6"/>'
def awan(x,y,s,c='#7D8799'): return f'<g transform="translate({x} {y}) scale({s})"><path d="M20 130 C-40 120 -20 40 50 55 C50 -10 160 -20 185 40 C230 0 320 30 295 85 C360 90 340 150 280 140 C240 175 180 165 160 145 C120 175 50 170 20 130Z" fill="{c}" stroke="{INKS}" stroke-width="7"/></g>'
def ledakan(cx,cy,r1,r2,c,n=16):
    p=' '.join(f'{cx+np.cos(i*np.pi/n)*(r2 if i%2 else r1):.0f},{cy+np.sin(i*np.pi/n)*(r2 if i%2 else r1):.0f}' for i in range(2*n))
    return f'<polygon points="{p}" fill="{c}" stroke="{INKS}" stroke-width="6" stroke-linejoin="round"/>'
def hujan(img,t,n,pj=46,warna=(255,236,214)):
    h,w=img.shape[:2]; g=np.random.default_rng(7); o=img.copy()
    for i,(x,y) in enumerate(g.uniform([0,0],[w+150,h],(n,2))):
        yy=(y+t*(1500+(i%5)*150))%h; xx=(x-t*240)%(w+150)-60
        cv2.line(o,(int(xx),int(yy)),(int(xx-pj*.2),int(yy+pj)),warna,4,cv2.LINE_AA)
    return cv2.addWeighted(o,.7,img,.3,0)
def tetes(img,x,y,r):
    x,y,r=int(x),int(y),int(r)
    pts=np.array([(x,y-int(r*2.1)),(x+int(r*.9),y-int(r*.4)),(x-int(r*.9),y-int(r*.4))])
    for col,tb in (((245,190,110),-1),(INK,7)):
        cv2.circle(img,(x,y),r,col,tb,cv2.LINE_AA)
    cv2.fillPoly(img,[pts],(245,190,110),cv2.LINE_AA); cv2.polylines(img,[pts[[1,0,2]]],False,INK,6,cv2.LINE_AA)
    cv2.circle(img,(x-r//3,y-r//4),max(3,r//4),(255,255,255),-1,cv2.LINE_AA); return img
def garis(img,t,y0,y1,n=9):
    h,w=img.shape[:2]; g=np.random.default_rng(2)
    for i in range(n):
        y=int(g.uniform(y0,y1)); x=int((g.uniform(0,w)-t*1900)%(w+300))-150; L=int(g.uniform(90,220))
        cv2.line(img,(x,y),(x+L,y),(255,255,255),int(g.uniform(5,11)),cv2.LINE_AA)
    return img
# ---------- balon dan tulisan ----------
def balon(w,h,lines,cx,cy,size,ekor=None,fill='#fff'):
    key=('t',w,h,tuple(lines),cx,cy,size,ekor,fill)
    if key not in _c:
        lines_=[l.upper() for l in lines]
        bw=max(FONT.getlength(l) for l in lines_)*size/100+size*1.5; bh=len(lines_)*size*1.08+size*.9
        x,y=cx-bw/2,cy-bh/2; s=''
        tail=''
        if ekor:
            ex,ey=ekor; by=cy+bh/2-8 if ey>cy else cy-bh/2+8; bx=min(max(ex,x+bw*.25),x+bw*.75)
            tail=f'M{bx-size*.4} {by} L{ex} {ey} L{bx+size*.4} {by}'
            s+=f'<path d="{tail}" fill="{fill}" stroke="{INKS}" stroke-width="7" stroke-linejoin="round"/>'
        s+=f'<rect x="{x}" y="{y}" width="{bw}" height="{bh}" rx="{bh*.46}" fill="{fill}" stroke="{INKS}" stroke-width="7"/>'
        if ekor: s+=f'<path d="{tail}Z" fill="{fill}"/>'
        s+=''.join(f'<text x="{cx}" y="{cy-(len(lines_)-1)*size*.54+size*.34+i*size*1.08:.0f}" text-anchor="middle" font-family="Comic Neue" font-weight="bold" font-size="{size}" fill="{INKS}">{l}</text>' for i,l in enumerate(lines_))
        _c[key]=(raster(s,w,h),(cx,cy))
    return _c[key]
def sfx(w,h,teks,cx,cy,size,rot,fill='#FFD54A'):
    key=('s',w,h,teks,cx,cy,size,rot,fill)
    if key not in _c:
        a=f'x="{cx}" y="{cy}" text-anchor="middle" font-family="Comic Neue" font-weight="bold" font-size="{size}"'
        _c[key]=(raster(f'<g transform="rotate({rot} {cx} {cy})"><text {a} fill="none" stroke="{INKS}" stroke-width="{size*.2:.0f}" stroke-linejoin="round">{teks}</text><text {a} fill="{fill}">{teks}</text></g>',w,h),(cx,cy))
    return _c[key]
def pop(img,b,t,mulai):
    if t<mulai: return img
    lay,c=b; a=min(1,(t-mulai)/.18)
    return over(img,lay if a>=1 else geser(lay,sc=.5+.62*a-.12*a*a,piv=c,dx=0,dy=0))
def kedip(t,*b): return any(0<=t-x<.11 for x in b)
# ---------- 9 adegan ----------
def p1(w,h,t,b):   # pembuka: teras siang
    img=polos(w,h,'#8FD0F5','#CDEBFA')
    img=bentuk(img,matahari(w-130,115,60)+lantai(w,h,h*.76,'#E4CDA6')+rumah(30,h*.76-290*1.05,1.05))
    kec=raster_cache('jemur1',f'<g transform="translate({w*.50} {h*.30}) scale({w*.46/680})">{TIANG}{"".join(BAJU)}</g>',w,h)
    img=over(img,kec)
    img=tampil(img,orang('hp','senyum',w,h,int(w*.44),int(h*.50),int(w*.13),kedip(t,1.2)),t,.4)
    if b: img=pop(img,balon(w,h,['Suatu siang di Jogja...'],int(w*.33),62,46,fill='#FFF1B8'),t,.2)
    return img
def p2(w,h,t,b):   # close-up santai
    img=polos(w,h,'#FFC857','#FFE3A3')
    img=bentuk(img,ledakan(w*.5,h*.62,w*.75,w*1.1,'#FFD679',20))
    img=tampil(img,orang('hp','senyum',w,h,int(w*.5),int(h*.57),int(w*.54),kedip(t,.9)),t,.5)
    if b: img=pop(img,balon(w,h,['Akhirnya,','iso selonjoran.'],int(w*.5),int(h*.165),66,(int(w*.57),int(h*.33))),t,.25)
    return img
def p3(w,h,t,b):   # tetes pertama
    img=polos(w,h,'#9FB4C9','#C6D3DF'); img=bentuk(img,awan(-60,-40,1.4))
    kena=t>.75; o=orang('hp','netral' if not kena else 'bingung',w,h,int(w*.33),int(h*.66),int(w*.5),False)
    img=tampil(img,o,t,.3)
    y=-40+(h*.585+40)*min(1,(t/.75)**2)
    img=tetes(img,w*.36,min(y,h*.585),24 if not kena else 20)
    if b: img=pop(img,sfx(w,h,'TIK!',int(w*.49),int(h*.22),110,-12,'#8ED0FF'),t,.75)
    return img
def p4(w,h,t,b):   # panik ekstrem
    img=polos(w,h,'#FF6B4A')
    img=bentuk(img,ledakan(w*.62,h*.55,w*.34,w*.95,'#FFB03A',18))
    j=np.sin(t*55)*7 if .3<t<1.1 else 0
    img=tampil(img,orang('hp','panik',w,h,int(w*.60),int(h*.60),int(w*.52)),t,1.4,dx=float(j))
    z=1+.14*ease((t-.25)/.25)
    img=geser(img,sc=z,piv=(w*.6,h*.6)) if z>1 else img
    if b: img=pop(img,balon(w,h,['LHO?!'],int(w*.48),int(h*.13),100),t,.35)
    return img
def p5(w,h,t,b):   # langit: petir
    img=polos(w,h,'#2E3552','#59627F')
    kilat=.35<=t<.45 or .55<=t<.62
    petir=f'<path d="M{w*.60} {h*.22} L{w*.50} {h*.52} L{w*.62} {h*.50} L{w*.48} {h*.86} L{w*.80} {h*.42} L{w*.66} {h*.44} L{w*.78} {h*.22}Z" fill="#FFE14D" stroke="{INKS}" stroke-width="8" stroke-linejoin="round"/>'
    if t>=.35: img=bentuk(img,petir)
    img=bentuk(img,awan(w*.02,-30,1.5,'#4B5268')+awan(w*.45,0,1.7,'#3C4358')+lantai(w,h,h*.9,'#1F2438')+f'<g transform="translate({w*.04} {h*.9-290*.7}) scale(.7)" opacity=".9">{rumah(0,0,1)}</g>')
    img=hujan(img,t,150,52,(215,190,170))
    if kilat: img=cv2.addWeighted(img,.35,np.full_like(img,255),.65,0)
    if b:
        img=pop(img,sfx(w,h,'DUARR!',int(w*.48),int(h*.55),118,-10),t,.4)
        img=pop(img,balon(w,h,['HUJAN!!'],int(w*.68),int(h*.74),80),t,.8)
    return img
def p6(w,h,t,b):   # sprint
    img=polos(w,h,'#FFD23F','#FFB400'); img=bentuk(img,lantai(w,h,h*.84,'#C98B4B'))
    img=garis(img,t,h*.12,h*.95,16)
    n=int(t*7)%2
    o=orang('lari','panik',w,h,int(w*.27),int(h*.36),int(w*.145),cermin=bool(n))
    img=tampil(img,o,t,1.8,dx=float(ease(t/1.6)*w*.17-w*.04),dy=float(-abs(np.sin(t*np.pi*3.5))*22))
    if b: img=pop(img,balon(w,h,['JEMURANKU!!'],int(w*.64),int(h*.19),76,(int(w*.43),int(h*.36))),t,.2)
    return img
def raster_cache(k,body,w,h):
    if (k,w,h) not in _c: _c[(k,w,h)]=raster(body,w,h)
    return _c[(k,w,h)]
def p7(w,h,t,b):   # sambar jemuran (tanpa badan, hanya baju beterbangan)
    img=polos(w,h,'#2FA39A','#7CCFC4'); img=garis(img,t,h*.2,h*.9,10)
    s=w/400; 
    img=bentuk(img,f'<path d="M-20 {h*.26} Q{w/2} {h*.33} {w+20} {h*.24}" fill="none" stroke="{INKS}" stroke-width="10"/>')
    for i,(bj,x0,y0) in enumerate([(0,62,90),(2,330,96),(1,214,96),(3,488,89)]):
        lay=raster_cache(f'baju{bj}',f'<g transform="translate({(w*(.08+.23*i))-x0*s*1.15} {h*.28-y0*s*1.15}) scale({s*1.15})">{BAJU[bj]}</g>',w,h)
        u=ease((t-.35-i*.22)/.45)
        if u<1: img=over(img,geser(lay,dx=-u*w*1.1,dy=-u*h*.3+float(np.sin(t*9+i))*4,ang=u*120,piv=(w*(.1+.23*i)+40,h*.4)))
    img=hujan(img,t,90)
    if b:
        img=pop(img,sfx(w,h,'SRET!',int(w*.33),int(h*.76),105,-12),t,.45)
        img=pop(img,sfx(w,h,'SRET!',int(w*.70),int(h*.89),85,9,'#fff'),t,.9)
    return img
def p8(w,h,t,b):   # selamat, tapi basah
    img=polos(w,h,'#45546E','#7E8DA6'); img=bentuk(img,awan(w*.6,-20,.9,'#343F55')+lantai(w,h,h*.90,'#6D6A70'))
    img=tampil(img,orang('cucian','pasrah',w,h,int(w*.62),int(h*.33),int(w*.19),kedip(t,1.3)),t,.3)
    img=hujan(img,t,230)
    if b:
        img=pop(img,balon(w,h,['Jemuran aman.'],int(w*.24),int(h*.17),50,(int(w*.50),int(h*.34))),t,.25)
        img=pop(img,balon(w,h,['Aku sing teles.'],int(w*.24),int(h*.52),50,(int(w*.48),int(h*.43))),t,1.7)
    return img
def p9(w,h,t,b):   # panas lagi
    u=ease(t/.6)
    img=polos(w,h,'#8FD0F5','#FFF3C4'); img=bentuk(img,matahari(w-120,110,66)+lantai(w,h,h*.91,'#E4CDA6'))
    if u<1: img=cv2.addWeighted(img,u,polos(w,h,'#45546E','#7E8DA6'),1-u,0)
    img=tampil(img,orang('garuk','bingung' if t<1.6 else 'pasrah',w,h,int(w*.33),int(h*.33),int(w*.19),kedip(t,1.9)),t,.4)
    if b:
        img=pop(img,balon(w,h,['Lho...','kok panas meneh?'],int(w*.72),int(h*.28),50,(int(w*.43),int(h*.36))),t,.6)
        img=pop(img,balon(w,h,['Tamat.'],int(w*.82),int(h*.78),48,fill='#FFF1B8'),t,1.7)
    return img
PANEL=[p1,p2,p3,p4,p5,p6,p7,p8,p9]
DUR=[2.0,2.0,1.6,1.4,1.8,1.9,1.8,2.4,2.8]
REP=[1.9,1.9,1.4,1.3,1.5,.8,.6,2.2,2.6]     # saat yang dipakai di halaman diam
# ---------- halaman & kamera ----------
S0=2.2; CX,CY=247,309     # halaman 495x620 -> layar
def halaman(isi,cam,fokus=None,u=0,ukuran=(W,H)):
    """cam=(skala,cx,cy) dalam satuan templat."""
    s,cx,cy=cam; ow,oh=ukuran
    img=np.full((oh,ow,3),255,np.uint8)
    for i,p in enumerate(POLY):
        pts=np.array([((x-cx)*s+ow/2,(y-cy)*s+oh/2) for x,y in p])
        if pts[:,0].max()<0 or pts[:,0].min()>ow or pts[:,1].max()<0 or pts[:,1].min()>oh: continue
        x0,y0=BOX[i][0],BOX[i][1]; z=ZOOM[i]; a=isi[i]; f=s/z
        while f<.55: a=cv2.resize(a,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA); f*=2
        M=np.float32([[f,0,(x0-cx)*s+ow/2],[0,f,(y0-cy)*s+oh/2]])
        lay=cv2.warpAffine(a,M,(ow,oh),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        if fokus is not None and i!=fokus and u>0:
            lay=cv2.addWeighted(lay,1-.75*u,np.full_like(lay,255),.75*u,0)
        ip=np.round(pts*16).astype(np.int32)
        m=np.zeros((oh,ow),np.uint8); cv2.fillPoly(m,[ip],255,cv2.LINE_AA,4)
        x_,y_,w_,h_=cv2.boundingRect(m)
        if w_ and h_:
            r=(slice(y_,y_+h_),slice(x_,x_+w_)); mm=cv2.merge([m[r]]*3)
            img[r]=cv2.add(cv2.multiply(lay[r],mm,scale=1/255),cv2.multiply(img[r],255-mm,scale=1/255))
        cv2.polylines(img,[ip],True,INK,max(2,int(round(s*1.6))),cv2.LINE_AA,4)
    return img
PENUH=(S0,CX,CY)
def antara(k,u):
    z=ZOOM[k]; s=S0*(z/S0)**u; w=(1-S0/s)/(1-S0/z)
    return (s,CX+(CTR[k][0]-CX)*w,CY+(CTR[k][1]-CY)*w)
def cetak(isi):   # feed 4:5
    return halaman(isi,(1080*.965/458,247,309),ukuran=(1080,1350))
INTRO,MASUK,KELUAR,AKHIR=.8,.4,.35,2.5
def urutan():
    q=[('diam',INTRO,0)]
    for k in range(9): q+=[('masuk',MASUK,k),('main',DUR[k],k),('keluar',KELUAR,k)]
    return q+[('diam',AKHIR,8)]
def diam(k,t,b): return PANEL[k](*UK[k],t,b)
MULAI=[.2,.25,.75,.35,.8,.2,.4,.25,.6]     # saat suara masuk di tiap panel (detik)
BICARA={1,2,3,5,7,8}                       # panel yang karakternya menggerakkan mulut
VO=[]; ENV=[]
def muat(d):
    for k in range(9):
        a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{d}/{k+1}.wav','-ac','1','-ar','44100','-f','f32le','-'],capture_output=True,check=True).stdout,np.float32)
        VO.append(a); n=44100//FPS
        e=np.array([np.sqrt(np.mean(a[i:i+n]**2)) for i in range(0,len(a),n)]); ENV.append(e/np.percentile(e,95))
        DUR[k]=max(DUR[k],MULAI[k]+len(a)/44100+.5)
def bentuk_mulut(k,t):
    i=int((t-MULAI[k])*FPS)
    if k not in BICARA or i<0 or i>=len(ENV[k]) or ENV[k][i]<.12: return None
    v=ENV[k][i]
    if v<.35: return 'I/E'
    if v<.6: return 'U' if (i//4)%2 else 'I/E'
    return 'A' if (i//5)%3 else 'O'
def main(out,png):
    akhir=[diam(k,REP[k],True) for k in range(9)]
    cv2.imwrite(png,cetak(akhir))
    tmp=tempfile.mkdtemp(); waktu={}; t0=0
    for j,d,k in urutan(): waktu[(j,k)]=t0; t0+=round(d*FPS)/FPS
    suara(tmp+'/s.wav',waktu,t0)
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-framerate',str(FPS),'-i','-','-i',tmp+'/s.wav',
        '-c:v','libx264','-crf','20','-preset','veryfast','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-shortest',out],stdin=subprocess.PIPE)
    isi=[diam(k,0,False) for k in range(9)]
    for j,d,k in urutan():
        n=int(round(d*FPS)); tetap=None
        for i in range(n):
            if j=='main':
                MULUT[0]=bentuk_mulut(k,i/FPS); a=diam(k,i/FPS,True); MULUT[0]=None; isi[k]=a
                f=halaman(isi,antara(k,1),k,1)
            elif j=='masuk': u=ease((i+1)/n); f=halaman(isi,antara(k,u),k,u)
            elif j=='keluar': u=1-ease((i+1)/n); f=halaman(isi,antara(k,u),k,u)
            else:
                if tetap is None: tetap=halaman(isi,PENUH)
                f=tetap
            p.stdin.write(f.tobytes())
    p.stdin.close(); assert p.wait()==0
    print('durasi',round(t0,1))
def suara(path,w,T):
    R=44100; x=np.zeros(int(R*T)); g=np.random.default_rng(5); ax=np.arange(len(x))/R
    def add(t,s):
        i=int(t*R); s=s[:max(0,len(x)-i)]; x[i:i+len(s)]+=s
    tt=lambda d: np.arange(int(R*d))/R
    halus=lambda s,n: np.convolve(s,np.ones(n)/n,'same')
    def whoosh(t,d,v): u=tt(d); add(t,halus(g.standard_normal(len(u)),18)*np.sin(np.pi*u/d)**2*v)
    def nada(t,f,d,v=.2,getar=0):
        u=tt(d); add(t,v*np.sin(2*np.pi*f*u+getar*np.sin(2*np.pi*6*u))*np.minimum(1,(d-u)*12)*np.minimum(1,u*200))
    for k in range(9): whoosh(w[('masuk',k)],MASUK,.45); whoosh(w[('keluar',k)],KELUAR,.3)
    for k,dt in ((0,.3),(0,.6),(1,.5),(1,1.3),(8,.7),(8,1.5)):
        u=tt(.14); add(w[('main',k)]+dt,.12*np.sin(2*np.pi*(3200*u+5000*u*u))*np.sin(np.pi*u/.14))
    u=tt(.12); add(w[('main',2)]+.75,.4*np.sin(2*np.pi*(1400*u-4000*u*u))*np.exp(-u*30))     # tik
    u=tt(.25); add(w[('main',3)]+.3,.3*np.sin(2*np.pi*(350*u+1500*u*u))*(1-u/.25))           # kaget
    u=tt(1.6); add(w[('main',4)]+.35,halus(g.standard_normal(len(u)),220)*np.exp(-u*2.2)*7)  # petir
    n=g.standard_normal(len(x)); n=n-halus(n,6)
    x+=n*np.clip((ax-w[('main',4)])/.6,0,1)*np.clip((w[('main',8)]+.6-ax)/.6,0,1)*.1          # hujan
    for k in range(int(DUR[5]*7)): u=tt(.09); add(w[('main',5)]+k/7,.55*np.sin(2*np.pi*(110-300*u)*u)*np.exp(-u*40))
    for dt in (.45,.67,.9,1.12): whoosh(w[('main',6)]+dt,.18,1.1)
    for i,f in enumerate((392,370,349)): nada(w[('main',7)]+1.05+i*.22,f,.2)
    for i,f in enumerate((523,659,784)): nada(w[('main',8)]+1.7+i*.1,f,.35,.16)
    for k in range(9):     # voice over, efek suara diturunkan selama orang bicara
        i=int((w[('main',k)]+MULAI[k])*R); a=VO[k][:len(x)-i]
        g_=np.ones(len(x)); g_[i:i+len(a)]=.45; x*=g_; x[i:i+len(a)]+=a
    x=np.clip(x,-.98,.98); x[-R//3:]*=np.linspace(1,0,R//3)
    f=wave.open(path,'w'); f.setnchannels(1); f.setsampwidth(2); f.setframerate(R); f.writeframes((x*32767).astype(np.int16).tobytes()); f.close()
if __name__=='__main__':
    muat(sys.argv[1]); main(sys.argv[2],'/tmp/halaman_vo.png')
