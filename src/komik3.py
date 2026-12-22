"""Komik v3: gerak, suara, dan layout sama dengan komik2_vo, tampilan mengikuti feed @bapackgenz.
python3 src/komik3.py --cek halaman.png | python3 src/komik3.py folder_suara hasil.mp4"""
import os, sys, glob, shutil
import cv2, numpy as np
from PIL import ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import komik2_vo as K
os.makedirs(os.path.expanduser('~/.fonts'),exist_ok=True)
for f in glob.glob('font/*.ttf'): shutil.copy(f,os.path.expanduser('~/.fonts/'))
# warna feed
KREM,HITAM,LIME,ORANYE,BIRU,KUNING='#FBF7EF','#14100E','#C6EE27','#FF6A0D','#0B45C9','#FFBE1A'
JUDUL=ImageFont.truetype('font/Poppins-Black.ttf',100); TULIS=ImageFont.truetype('font/Kalam-Bold.ttf',100)
PP='font-family="Poppins Black"'; KL='font-family="Kalam" font-weight="bold"'
# ---------- latar ----------
LATAR={('#8FD0F5','#CDEBFA'):('#BFD3FF','#E6EEFF'), ('#FFC857','#FFE3A3'):(KREM,KREM), ('#9FB4C9','#C6D3DF'):('#86A6EC','#BACBF4'),
 ('#FF6B4A',None):(ORANYE,ORANYE), ('#2E3552','#59627F'):('#0A2F8F','#2A55C4'), ('#FFD23F','#FFB400'):(LIME,LIME),
 ('#2FA39A','#7CCFC4'):(ORANYE,'#FF9A52'), ('#45546E','#7E8DA6'):('#16408F','#4C74C9'), ('#8FD0F5','#FFF3C4'):(KREM,KREM)}
_polos,_bentuk=K.polos,K.bentuk
K.polos=lambda w,h,a,b=None:_polos(w,h,*LATAR.get((a,b),(a,b)))
GANTI={'#FFD679':'#E4F79A','#FFB03A':KUNING,'#FFD54A':KUNING,'#E4CDA6':'#F1E4C8'}
def bentuk(img,body):
    for a,b in GANTI.items(): body=body.replace(a,b)
    return _bentuk(img,body)
K.bentuk=bentuk
# ---------- karakter stiker bergaris putih ----------
_tampil=K.tampil
def tampil(img,o,t,goyang=1.0,dx=0,dy=0):
    lay=_tampil(np.zeros_like(img),o,t,goyang,dx,dy)     # di atas hitam
    lay2=_tampil(np.full_like(img,255),o,t,goyang,dx,dy) # di atas putih -> alpha
    a=255-cv2.subtract(lay2,lay)[...,1]
    r=int(np.clip(img.shape[1]*.011,6,16))
    d=cv2.dilate(a,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1)))
    d=cv2.merge([cv2.GaussianBlur(d,(3,3),0)]*3)
    dasar=cv2.add(cv2.multiply(img,255-d,scale=1/255),d)
    return cv2.add(lay,cv2.multiply(dasar,cv2.merge([255-a]*3),scale=1/255))
K.tampil=tampil
# ---------- balon dan tulisan ----------
TERIAK={'LHO?!','HUJAN!!','JEMURANKU!!'}
def balon(w,h,lines,cx,cy,size,ekor=None,fill='#fff'):
    key=('t3',w,h,tuple(lines),cx,cy,size,ekor,fill)
    if key not in K._c:
        narasi=fill!='#fff'                    # keterangan: tulisan tangan di blok lime
        teriak=lines[0] in TERIAK
        L=list(lines) if narasi else [l.upper() for l in lines]
        font,fam,fs=(TULIS,KL,size*1.02) if narasi else (JUDUL,PP,size*.84)
        warna=LIME if narasi else ORANYE if teriak else '#fff'; tinta='#fff' if teriak else HITAM
        bw=max(font.getlength(l) for l in L)*fs/100+fs*1.3; bh=len(L)*fs*1.16+fs*.75
        x,y=cx-bw/2,cy-bh/2; s=''; tail=''
        if ekor:
            ex,ey=ekor; by=cy+bh/2-8 if ey>cy else cy-bh/2+8; bx=min(max(ex,x+bw*.25),x+bw*.75)
            tail=f'M{bx-fs*.4} {by} L{ex} {ey} L{bx+fs*.4} {by}'
            s+=f'<path d="{tail}" fill="{warna}" stroke="{HITAM}" stroke-width="7" stroke-linejoin="round"/>'
        garis='' if narasi else f'stroke="{HITAM}" stroke-width="7"'
        s+=f'<rect x="{x}" y="{y}" width="{bw}" height="{bh}" rx="{fs*.45}" fill="{warna}" {garis}/>'
        if ekor: s+=f'<path d="{tail}Z" fill="{warna}"/>'
        s+=''.join(f'<text x="{cx}" y="{cy-(len(L)-1)*fs*.58+fs*.35+i*fs*1.16:.0f}" text-anchor="middle" {fam} font-size="{fs:.0f}" fill="{tinta}">{l}</text>' for i,l in enumerate(L))
        if narasi: s=f'<g transform="rotate(-2.5 {cx} {cy})">{s}</g>'
        K._c[key]=(K.raster(s,w,h),(cx,cy))
    return K._c[key]
def sfx(w,h,teks,cx,cy,size,rot,fill=KUNING):
    fill={'#8ED0FF':BIRU,'#FFD54A':ORANYE,KUNING:ORANYE,'#fff':BIRU}.get(fill,fill)
    key=('s3',w,h,teks,cx,cy,size,rot,fill)
    if key not in K._c:
        fs=size*.86; a=f'x="{cx}" y="{cy}" text-anchor="middle" {PP} font-size="{fs:.0f}"'
        K._c[key]=(K.raster(f'<g transform="rotate({rot} {cx} {cy})" stroke-linejoin="round">'
            f'<text {a} fill="none" stroke="{HITAM}" stroke-width="{fs*.34:.0f}">{teks}</text><text {a} fill="none" stroke="#fff" stroke-width="{fs*.22:.0f}">{teks}</text><text {a} fill="{fill}">{teks}</text></g>',w,h),(cx,cy))
    return K._c[key]
K.balon,K.sfx=balon,sfx
# ---------- atribut: coretan lime dan bintang ----------
def coretan(x,y,arah,u,warna=LIME):
    return ''.join(f'<path d="M{x+arah*u*.25*abs(i)} {y+i*u*.75} l{arah*u} {i*u*.45}" stroke="{warna}" stroke-width="{u*.3:.0f}" stroke-linecap="round" fill="none"/>' for i in (-1,0,1))
def bintang(x,y,r):
    p=' '.join(f'{x+np.sin(i*np.pi/5)*(r if i%2==0 else r*.45):.0f},{y-np.cos(i*np.pi/5)*(r if i%2==0 else r*.45):.0f}' for i in range(10))
    return f'<polygon points="{p}" fill="none" stroke="{KUNING}" stroke-width="{r*.24:.0f}" stroke-linejoin="round"/>'
# posisi (x,y relatif panel): coretan kiri, coretan kanan, bintang
HIAS={0:(None,None,(.55,.30)),1:((.09,.40),(.91,.40),(.86,.24)),2:(None,(.88,.45),(.72,.62)),5:(None,None,(.90,.62)),8:((.07,.50),None,(.93,.55))}
def hias(k,f):
    def p(w,h,t,b):
        img=f(w,h,t,b); kiri,kanan,bt=HIAS[k]; u=w*.055
        s=(coretan(kiri[0]*w,kiri[1]*h,-1,u) if kiri else '')+(coretan(kanan[0]*w,kanan[1]*h,1,u) if kanan else '')+bintang(bt[0]*w,bt[1]*h,u*.6)
        return _bentuk(img,s)
    return p
for k in HIAS: K.PANEL[k]=hias(k,K.PANEL[k])
# ---------- halaman krem ----------
def latar_halaman(ow,oh,s,cx,cy):
    """Margin halaman: @bapackgenz, coretan, bintang (ikut ter-zoom bersama halaman)."""
    key=('hal',ow,oh)
    atas=(17-cy_ref(oh))*ref(ow,oh)+oh/2
    if key not in K._c:
        r=ref(ow,oh); kiri=(18-247)*r+ow/2; kanan=(476-247)*r+ow/2; bawah=(601-309)*r+oh/2
        besar=oh>1500; fs=64 if besar else 30
        svg=f'<rect width="{ow}" height="{oh}" fill="{KREM}"/><text x="{kiri}" y="{atas-(60 if besar else 8)}" {KL} font-size="{fs}" fill="{HITAM}">@bapackgenz</text>'
        if besar:
            svg+=coretan(kanan-70,atas-105,1,46)+bintang(kanan-190,atas-90,26)+bintang(kiri+40,bawah+110,26)+coretan(kiri+200,bawah+120,-1,46)
            svg+=f'<text x="{kanan}" y="{bawah+135}" text-anchor="end" {KL} font-size="52" fill="{HITAM}">sampai habis ya</text>'
        K._c[key]=K.raster(svg,ow,oh)[...,:3]
    r=ref(ow,oh); q=s/r
    M=np.float32([[q,0,ow/2-s*cx-q*(ow/2-r*247)],[0,q,oh/2-s*cy-q*(oh/2-r*309)]])
    return cv2.warpAffine(K._c[key],M,(ow,oh),flags=cv2.INTER_LINEAR,borderValue=K.hexbgr(KREM))
ref=lambda ow,oh: K.S0 if oh>1500 else ow*.965/458
cy_ref=lambda oh: 309
def halaman(isi,cam,fokus=None,u=0,ukuran=(K.W,K.H)):
    s,cx,cy=cam; ow,oh=ukuran
    img=latar_halaman(ow,oh,s,cx,cy)
    krem=np.array(K.hexbgr(KREM),np.uint8)
    for i,p in enumerate(K.POLY):
        pts=np.array([((x-cx)*s+ow/2,(y-cy)*s+oh/2) for x,y in p])
        if pts[:,0].max()<0 or pts[:,0].min()>ow or pts[:,1].max()<0 or pts[:,1].min()>oh: continue
        x0,y0=K.BOX[i][0],K.BOX[i][1]; a=isi[i]; f=s/K.ZOOM[i]
        while f<.55: a=cv2.resize(a,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA); f*=2
        M=np.float32([[f,0,(x0-cx)*s+ow/2],[0,f,(y0-cy)*s+oh/2]])
        lay=cv2.warpAffine(a,M,(ow,oh),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        if fokus is not None and i!=fokus and u>0:
            lay=cv2.addWeighted(lay,1-.75*u,np.full_like(lay,krem),.75*u,0)
        ip=np.round(pts*16).astype(np.int32)
        m=np.zeros((oh,ow),np.uint8); cv2.fillPoly(m,[ip],255,cv2.LINE_AA,4)
        x_,y_,w_,h_=cv2.boundingRect(m)
        if w_ and h_:
            r=(slice(y_,y_+h_),slice(x_,x_+w_)); mm=cv2.merge([m[r]]*3)
            img[r]=cv2.add(cv2.multiply(lay[r],mm,scale=1/255),cv2.multiply(img[r],255-mm,scale=1/255))
        cv2.polylines(img,[ip],True,K.hexbgr(HITAM),max(2,int(round(s*2.0))),cv2.LINE_AA,4)
    return img
K.halaman=halaman
if __name__=='__main__':
    if sys.argv[1]=='--cek':
        cv2.imwrite(sys.argv[2],K.cetak([K.diam(k,K.REP[k],True) for k in range(9)]))
        cv2.imwrite(sys.argv[2].replace('.png','_video.png'),K.halaman([K.diam(k,K.REP[k],True) for k in range(9)],K.PENUH))
    else: K.muat(sys.argv[1]); K.main(sys.argv[2],'/tmp/halaman_v3.png')
