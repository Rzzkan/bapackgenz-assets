"""Komik 4 panel + kamera zoom per adegan: python3 src/komik.py hasil.mp4 halaman.png"""
import os, sys, subprocess, tempfile, wave
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from klip_jemuran import *   # latar, pose, jemuran, hujan, awan (aset yang sama)
INK=(12,16,27); CREAM=(236,248,255)
def balon(lines,y,ekor=None,ukuran=86):
    h=int(len(lines)*ukuran*1.3+70); b=''
    if ekor: b+=f'<path d="M{ekor[0]-70} {y+h-12} L{ekor[0]} {y+h+ekor[1]} L{ekor[0]+50} {y+h-12}" fill="#fff" stroke="#1B100C" stroke-width="12" stroke-linejoin="round"/>'
    b+=f'<rect x="70" y="{y}" width="940" height="{h}" rx="90" fill="#fff" stroke="#1B100C" stroke-width="12"/>'
    if ekor: b+=f'<path d="M{ekor[0]-60} {y+h-14} L{ekor[0]} {y+h+ekor[1]-22} L{ekor[0]+40} {y+h-14}Z" fill="#fff"/>'
    b+=''.join(f'<text x="540" y="{y+ukuran+38+i*ukuran*1.3:.0f}" text-anchor="middle" font-family="sans-serif" font-weight="bold" font-size="{ukuran}" fill="#1B100C">{l}</text>' for i,l in enumerate(lines))
    return raster(doc(W,H,b)),(540,y+h//2)
B1=balon(['Akhirnya...','bisa santai.'],110,(360,130))
B2=balon(['LHO, HUJAN?!'],120,None,108)
B3=balon(['JEMURANKU!!'],120,(620,120),108)
B4=balon(['Jemuran aman.'],80); B5=balon(['Aku yang basah.'],330,(540,110))
def pop(img,b,t,mulai):
    if t<mulai: return img
    lay,(cx,cy)=b; a=min(1,(t-mulai)/.18); s=1 if a>=1 else .5+.62*a-.12*a*a
    return over(img,lay if s==1 else cv2.warpAffine(lay,np.float32([[s,0,cx*(1-s)],[0,s,cy*(1-s)]]),(W,H)))
def langit(m,rain,t):
    img=BG.copy()
    if m: img=cv2.addWeighted(img,1-.34*m,np.full_like(img,(120,90,70)),.34*m,0); img=awan(img,m)
    return img
def zoomin(img,z,cx,cy):   # titik (cx,cy) dibawa ke tengah layar
    M=np.float32([[z,0,540-cx*z],[0,z,960-cy*z]])
    M[0,2]=min(0,max(M[0,2],W-W*z)); M[1,2]=min(0,max(M[1,2],H-H*z))
    return cv2.warpAffine(img,M,(W,H),flags=cv2.INTER_LINEAR)
def panel1(t):
    img=jemuran(langit(0,0,t),5,t,2)
    img=taruh(img,pose(P['hp'],'senyum' if t>1.2 else 'netral',t,.4,1.7<t<1.82),360,1800,.86,KAKI['hp'])
    return pop(img,B1,t,.35)
def panel2(t):
    m=ease(t/.5); img=jemuran(langit(m,0,t),5,t,8)
    loncat=max(0,np.sin((t-.55)*np.pi/.35))*50 if .55<=t<.9 else 0
    img=taruh(img,pose(P['hp'],'netral' if t<.55 else 'panik',t,1),540,1800-loncat,.86,KAKI['hp'])
    img=zoomin(img,1+.5*ease((t-.55)/.3),540,900)
    img=hujan(img,t,0 if t<.3 else min(.6,.2+t*.2))
    if .55<=t<.65 or .75<=t<.8: img=cv2.addWeighted(img,.35,np.full_like(img,255),.65,0)
    return pop(img,B2,t,.6)
def panel3(t):
    nb=max(0,5-int(max(0,t-.7)/.26))
    img=jemuran(langit(1,1,t),nb,t,10)
    x=540+float(np.sin(t*4.2-1.6))*230; y=1810-abs(float(np.sin(t*np.pi*3)))*60
    for k in range(3):
        arah=1 if np.cos(t*4.2-1.6)>0 else -1; px,py=int(x-arah*(230+k*85)),int(1800+k*14)
        cv2.circle(img,(px,py),44-k*10,(196,208,220),-1,cv2.LINE_AA); cv2.circle(img,(px,py),44-k*10,INK,5,cv2.LINE_AA)
    img=taruh(img,pose(P['lari' if int(t*6)%2==0 else 'lari2'],'panik',t,1.6),x,y,.84,KAKI['lari'])
    return pop(hujan(img,t,.75),B3,t,.2)
def panel4(t):
    img=jemuran(langit(1,1,t),0,t,0)
    img=taruh(img,pose(P['cucian'],'pasrah' if t<1.5 else 'senyum',t,.5,.9<t<1.02),540,1960,1.0,KAKI['cucian'])
    img=hujan(img,t,1)
    return pop(pop(img,B4,t,.3),B5,t,1.2)
PANEL=[panel1,panel2,panel3,panel4]
DUR=[2.4,2.2,2.4,2.8]
# ---------- halaman komik ----------
PW,PH=480,853
POS=[(40,140),(560,140),(40,1023),(560,1023)]
JUDUL=raster(doc(W,140,'<text x="540" y="100" text-anchor="middle" font-family="sans-serif" font-weight="bold" font-size="78" fill="#1B100C">SPRINT JEMURAN</text>'))
def kecil(f): return cv2.resize(f,(PW*2,PH*2),interpolation=cv2.INTER_AREA)
def halaman(isi,u=0,k=0):
    """u=0 seluruh halaman, u=1 penuh di panel k. isi = 4 gambar ukuran 2x panel."""
    S=(W/PW)**u                      # zoom skala logaritmik
    w=(1-1/S)/(1-PW/W)
    cx=540+(POS[k][0]+PW/2-540)*w; cy=960+(POS[k][1]+PH/2-960)*w
    def M(x,y,sc): return np.float32([[S*sc,0,(x-cx)*S+540],[0,S*sc,(y-cy)*S+960]])
    img=np.full((H,W,3),CREAM,np.uint8)
    img=over(img,cv2.warpAffine(JUDUL,M(0,0,1),(W,H)))
    for i,(x,y) in enumerate(POS):
        p0=(int(round((x-cx)*S+540)),int(round((y-cy)*S+960))); p1=(int(round((x+PW-cx)*S+540)),int(round((y+PH-cy)*S+960)))
        if p1[0]<0 or p0[0]>W or p1[1]<0 or p0[1]>H: continue
        cv2.warpAffine(isi[i],M(x,y,.5),(W,H),dst=img,flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_TRANSPARENT)
        cv2.rectangle(img,p0,p1,INK,max(2,int(7*S)),cv2.LINE_AA)
    return img
# ---------- urutan ----------
INTRO,MASUK,KELUAR,JEDA,AKHIR=.8,.55,.45,.12,2.2
def urutan():
    """daftar (jenis, lama, panel)"""
    q=[('diam',INTRO,0)]
    for k in range(4): q+=[('masuk',MASUK,k),('main',DUR[k],k),('keluar',KELUAR,k),('diam',JEDA if k<3 else AKHIR,k)]
    return q
def main(out,png):
    awal=[kecil(PANEL[k](0)) for k in range(4)]
    akhir=[kecil(PANEL[k](t)) for k,t in enumerate((2.0,1.4,1.1,2.6))]
    cv2.imwrite(png,halaman(akhir))
    tmp=tempfile.mkdtemp(); waktu={}; t0=0
    for j,d,k in urutan():
        waktu[(j,k)]=t0; t0+=d
    suara(tmp+'/s.wav',waktu,t0)
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-framerate',str(FPS),'-i','-','-i',tmp+'/s.wav',
        '-c:v','libx264','-crf','20','-preset','veryfast','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-shortest',out],stdin=subprocess.PIPE)
    isi=list(awal)
    for j,d,k in urutan():
        n=int(round(d*FPS))
        for i in range(n):
            if j=='main':
                f=PANEL[k](i/FPS)
                if i==n-1: isi[k]=kecil(f)
            elif j=='masuk': f=halaman(isi,ease((i+1)/n),k)
            elif j=='keluar': f=halaman(isi,1-ease((i+1)/n),k)
            else: f=halaman(isi)
            p.stdin.write(f.tobytes())
    p.stdin.close(); assert p.wait()==0
    print('durasi',round(t0,2))
def suara(path,w,T):
    R=44100; x=np.zeros(int(R*T)); g=np.random.default_rng(5)
    def add(t,s):
        i=int(t*R); s=s[:max(0,len(x)-i)]; x[i:i+len(s)]+=s
    tt=lambda d: np.arange(int(R*d))/R
    halus=lambda s,n: np.convolve(s,np.ones(n)/n,'same')
    for k in range(4):                     # whoosh zoom
        for t,d in ((w[('masuk',k)],MASUK),(w[('keluar',k)],KELUAR)):
            u=tt(d); add(t,halus(g.standard_normal(len(u)),18)*np.sin(np.pi*u/d)**2*.5)
    for dt in (.3,.55,1.4,1.65):           # burung
        u=tt(.14); add(w[('main',0)]+dt,.12*np.sin(2*np.pi*(3200*u+5000*u*u))*np.sin(np.pi*u/.14))
    hj=w[('main',1)]+.3; n=g.standard_normal(len(x)); n=n-halus(n,6); ax=np.arange(len(x))/R
    x+=n*np.clip((ax-hj)/1.5,0,1)*.11
    u=tt(1.6); add(w[('main',1)]+.55,halus(g.standard_normal(len(u)),220)*np.exp(-u*2.2)*7)
    u=tt(.25); add(w[('main',1)]+.6,.3*np.sin(2*np.pi*(350*u+1500*u*u))*(1-u/.25))
    for k in range(int(DUR[2]*6)):         # langkah
        u=tt(.09); add(w[('main',2)]+k/6,.55*np.sin(2*np.pi*(110-300*u)*u)*np.exp(-u*40))
    for k in range(5):                     # baju diambil
        u=tt(.08); add(w[('main',2)]+.96+k*.26,.3*np.sin(2*np.pi*(600+4000*u)*u)*np.sin(np.pi*u/.08))
    for k,f in enumerate((392,370,349,330)):
        u=tt(.22 if k<3 else .7); add(w[('main',3)]+1.25+k*.24,.2*np.sin(2*np.pi*f*u+2*np.sin(2*np.pi*6*u))*np.minimum(1,(u[-1]-u)*12))
    x=np.clip(x,-.98,.98); x[-R//3:]*=np.linspace(1,0,R//3)
    f=wave.open(path,'w'); f.setnchannels(1); f.setsampwidth(2); f.setframerate(R); f.writeframes((x*32767).astype(np.int16).tobytes()); f.close()
if __name__=='__main__':
    if sys.argv[1]=='--cek':
        akhir=[kecil(PANEL[k](t)) for k,t in enumerate((2.0,1.4,1.1,2.6))]
        cv2.imwrite('/tmp/cek.png',np.hstack([cv2.resize(a,(540,960)) for a in (halaman(akhir),halaman(akhir,.5,1),PANEL[0](2.0),PANEL[1](1.4),PANEL[2](1.1),PANEL[3](2.6))]))
    else: main(sys.argv[1],sys.argv[2])
