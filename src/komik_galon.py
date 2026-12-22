"""Komik "Niat beli galon" (layout B: satu panel besar + 4 kecil), gaya feed @bapackgenz.
python3 src/komik_galon.py --cek halaman.png | python3 src/komik_galon.py folder_suara hasil.mp4"""
import os, sys, subprocess, tempfile, wave
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import komik3 as G
K=G.K; S=K.INKS; KREM,HITAM,LIME,ORANYE,BIRU,KUNING=G.KREM,G.HITAM,G.LIME,G.ORANYE,G.BIRU,G.KUNING
FPS,W,H=K.FPS,K.W,K.H
for n in ('galon-kosong','galon-penuh'): K.POSE[n]=K.POSE['cucian']
# ---------- layout B ----------
K.POLY=[[(18,17),(250,17),(228,170),(18,170)], [(264,17),(476,17),(476,170),(242,170)],
        [(18,184),(476,184),(476,430),(18,402)],
        [(18,416),(236,429),(261,601),(18,601)], [(250,430),(476,444),(476,601),(275,601)]]
K.BOX=[(min(x for x,y in p),min(y for x,y in p),max(x for x,y in p),max(y for x,y in p)) for p in K.POLY]
K.ZOOM=[min(1010/(x1-x0),1500/(y1-y0)) for x0,y0,x1,y1 in K.BOX]; K.ZOOM[2]=3.3
K.UK=[(int(round((x1-x0)*z)),int(round((y1-y0)*z))) for (x0,y0,x1,y1),z in zip(K.BOX,K.ZOOM)]
K.CTR=[((x0+x1)/2,(y0+y1)/2) for x0,y0,x1,y1 in K.BOX]
N=5
# ---------- properti baru: mobil, motor, Tugu ----------
def roda(x,y,r): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{HITAM}"/><circle cx="{x}" cy="{y}" r="{r*.42:.0f}" fill="#D9D3C7"/>'
def mobil(x,y,s,c,plat):
    """x,y = kiri bawah roda; lebar 360*s. Huruf plat saja, nomornya disamarkan."""
    return (f'<g transform="translate({x} {y}) scale({s})" stroke="{HITAM}" stroke-width="7" stroke-linejoin="round">'
      f'<path d="M10 -40 V-105 Q14 -125 50 -128 L95 -188 Q103 -198 120 -198 H245 Q262 -198 272 -186 L312 -128 Q352 -122 354 -95 V-40Z" fill="{c}"/>'
      '<path d="M112 -180 H172 V-130 H78Z M192 -180 H248 L287 -130 H192Z" fill="#CFE9FF"/>'
      +roda(85,-38,36)+roda(280,-38,36)+
      f'<rect x="124" y="-92" width="120" height="38" rx="6" fill="#fff" stroke-width="5"/><text x="184" y="-64" text-anchor="middle" font-family="Poppins Black" font-size="28" fill="{HITAM}" stroke="none">{plat} ••••</text></g>')
def motor(x,y,s,c):
    return (f'<g transform="translate({x} {y}) scale({s})" stroke="{HITAM}" stroke-width="7" stroke-linejoin="round">'
      +roda(40,-30,30)+roda(170,-30,30)+
      f'<path d="M30 -45 L70 -90 H135 L150 -55 L175 -40 L120 -35 L60 -35Z" fill="{c}"/><path d="M150 -55 L135 -130 h30" fill="none" stroke-width="10"/>'
      f'<path d="M75 -90 L70 -150 Q85 -178 112 -160 L120 -100 L135 -88 L130 -52" fill="#3A3F4A"/><circle cx="96" cy="-186" r="30" fill="{c}"/><path d="M100 -190 h28 v16 h-22Z" fill="#CFE9FF"/></g>')
def tugu(x,y,s):
    return (f'<g transform="translate({x} {y}) scale({s})" stroke="{HITAM}" stroke-width="6" stroke-linejoin="round" fill="#FFF7E2">'
      '<rect x="-55" y="-60" width="110" height="60"/><rect x="-35" y="-120" width="70" height="60"/><path d="M-24 -120 L-14 -300 H14 L24 -120Z"/>'
      f'<path d="M-14 -300 L0 -345 L14 -300Z" fill="{KUNING}"/><circle cx="0" cy="-355" r="11" fill="{KUNING}"/></g>')
def jalan(w,h,y): return (K.lantai(w,h,y,'#565B66')+''.join(f'<rect x="{x}" y="{y+(h-y)*.55}" width="70" height="14" fill="#F2EFE6"/>' for x in range(10,w,150)))
# ---------- 5 adegan ----------
def p1(w,h,t,b):   # di rumah, galon kosong
    img=K.polos(w,h,KREM)
    img=K.bentuk(img,f'<rect x="{w*.08}" y="{h*.46}" width="{w*.24}" height="{h*.42}" fill="#C9773D" stroke="{S}" stroke-width="7"/><circle cx="{w*.28}" cy="{h*.68}" r="11" fill="{KUNING}" stroke="{S}" stroke-width="5"/>'
        +K.lantai(w,h,h*.88,'#E8D7B4')+G.bintang(w*.92,h*.14,30))
    img=K.tampil(img,K.orang('galon-kosong','senyum',w,h,int(w*.68),int(h*.34),int(w*.17),K.kedip(t,1.3)),t,.4)
    if b: img=K.pop(img,K.balon(w,h,['Keluar bentar ya,','beli galon.'],int(w*.31),int(h*.19),54,(int(w*.57),int(h*.33))),t,.2)
    return img
def p2(w,h,t,b):   # terjebak di balik setir (dibingkai jendela mobil)
    img=K.polos(w,h,ORANYE,'#FF9A52')
    o=K.orang('hp','bingung' if t<1.2 else 'pasrah',w,h,int(w*.5),int(h*.60),int(w*.34),K.kedip(t,.9))
    img=K.tampil(img,o,t,.3,dy=float(np.sin(t*34)*2))
    bingkai=(f'<path fill-rule="evenodd" fill="{BIRU}" stroke="{S}" stroke-width="10" d="M-20 -20 H{w+20} V{h+20} H-20Z M{w*.17} {h*.25} Q{w*.2} {h*.21} {w*.27} {h*.21} H{w*.8} Q{w*.88} {h*.21} {w*.9} {h*.27} L{w*.95} {h*.82} H{w*.05}Z"/>'
        f'<circle cx="{w*.30}" cy="{h*1.10}" r="{w*.24}" fill="none" stroke="{S}" stroke-width="34"/>')
    img=K.bentuk(img,bingkai)
    if b:
        img=K.pop(img,K.sfx(w,h,'TIN! TIN!',int(w*.62),int(h*.88),92,-9),t,.5)
        img=K.pop(img,K.balon(w,h,['Walah. Jogja libur','akhir tahun.'],int(w*.5),int(h*.11),56,fill='#FFF1B8'),t,.2)
    return img
MOBIL=[(.00,'#FFFFFF','B'),(.34,'#D9534F','D'),(.68,'#8E6BC1','L')]
def p3(w,h,t,b):   # jalan macet, hitung plat
    img=K.polos(w,h,'#BFD3FF','#E6EEFF')
    img=K.bentuk(img,K.matahari(w*.92,h*.16,h*.07)+K.awan(w*.04,h*.02,1.1,'#fff')+tugu(w*.5,h*.62,h/640)+jalan(w,h,h*.62))
    maju=float(np.sin(t*2.2))*6
    atas=''.join(mobil(w*x,h*.73,w/1250,c,p) for x,c,p in [(.02,'#F4B400','H'),(.37,'#2FA39A','F'),(.71,'#FFFFFF','N')])
    img=K.bentuk(img,atas)
    o=K.orang('hp','pasrah' if t>1.2 else 'netral',w,h,int(w*.17),int(h*.57),int(w*.085),K.kedip(t,1.6))
    img=K.tampil(img,o,t,.3,dx=maju)
    img=K.bentuk(img,mobil(w*.04,h*.985,w/1250,LIME,'AB')+mobil(w*.37,h*.985,w/1250,'#D9534F','B')+mobil(w*.70,h*.985,w/1250,'#8E6BC1','D'))
    img=K.bentuk(img,motor(w*.625,h*.99,h/900,ORANYE))
    if b:
        img=K.pop(img,K.sfx(w,h,'TIN!',int(w*.46),int(h*.47),int(h*.085),-10),t,.35)
        img=K.pop(img,K.sfx(w,h,'BRUM',int(w*.86),int(h*.55),int(h*.075),8,BIRU),t,1.1)
        img=K.pop(img,K.balon(w,h,['Plat luar kota','ke-27...'],int(w*.33),int(h*.17),int(h*.072),(int(w*.20),int(h*.45))),t,.7)
    return img
def p4(w,h,t,b):   # close-up pasrah, sudah sore
    img=K.polos(w,h,'#0A2F8F','#2A55C4')
    img=K.bentuk(img,G.bintang(w*.12,h*.42,30)+G.bintang(w*.90,h*.55,22))
    img=K.tampil(img,K.orang('hp','pasrah',w,h,int(w*.5),int(h*.62),int(w*.56),K.kedip(t,.9,2.0)),t,.25)
    if b: img=K.pop(img,K.balon(w,h,['Ke-48.','Udah hafal.'],int(w*.5),int(h*.15),70,(int(w*.55),int(h*.32))),t,.25)
    return img
def p5(w,h,t,b):   # pulang, galon penuh
    img=K.polos(w,h,LIME)
    img=K.bentuk(img,K.ledakan(w*.5,h*.62,w*.55,w*1.1,'#E4F79A',18)+K.lantai(w,h,h*.90,'#E8D7B4'))
    img=K.tampil(img,K.orang('galon-penuh','senyum',w,h,int(w*.32),int(h*.34),int(w*.17),K.kedip(t,1.4)),t,.4)
    if b:
        img=K.pop(img,K.balon(w,h,['Jangan tanya','kok lama.'],int(w*.70),int(h*.19),54,(int(w*.43),int(h*.33))),t,.25)
        img=K.pop(img,K.balon(w,h,['Tamat.'],int(w*.76),int(h*.82),50,fill='#FFF1B8'),t,1.6)
    return img
PANEL=[p1,p2,p3,p4,p5]
DUR=[2.0,2.4,3.4,2.2,2.8]; REP=[1.9,1.9,3.0,1.8,2.6]; MULAI=[.25,.25,.7,.3,.3]
BICARA={0,3,4}       # p2 = narasi, p3 karakternya kecil
INTRO,MASUK,KELUAR,AKHIR=.8,.4,.35,2.5
def antara(k,u,v=0):
    """v: geser samping (0..1) di panel besar."""
    z=K.ZOOM[k]; s=K.S0*(z/K.S0)**u; a=(1-K.S0/s)/(1-K.S0/z)
    cx,cy=K.CTR[k]
    if k==2: x0,_,x1,_=K.BOX[k]; setengah=W/2/z; cx=x0+setengah+(x1-x0-2*setengah)*v
    return (s,K.CX+(cx-K.CX)*a,K.CY+(cy-K.CY)*a)
def diam(k,t,b): return PANEL[k](*K.UK[k],t,b)
def main(d,out):
    vo=[]; env=[]
    for k in range(N):
        a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{d}/{k+1}.wav','-ac','1','-ar','44100','-f','f32le','-'],capture_output=True,check=True).stdout,np.float32)
        vo.append(a); n=44100//FPS
        e=np.array([np.sqrt(np.mean(a[i:i+n]**2)) for i in range(0,len(a),n)]); env.append(e/np.percentile(e,95))
        DUR[k]=max(DUR[k],MULAI[k]+len(a)/44100+.5)
    K.BICARA,K.MULAI,K.ENV=BICARA,MULAI,env
    q=[('diam',INTRO,0)]
    for k in range(N): q+=[('masuk',MASUK,k),('main',DUR[k],k),('keluar',KELUAR,k)]
    q+=[('diam',AKHIR,N-1)]
    waktu={}; t0=0
    for j,dur,k in q: waktu[(j,k)]=t0; t0+=round(dur*FPS)/FPS
    tmp=tempfile.mkdtemp(); suara(tmp+'/s.wav',waktu,t0,vo)
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-framerate',str(FPS),'-i','-','-i',tmp+'/s.wav',
        '-c:v','libx264','-crf','20','-preset','veryfast','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-shortest',out],stdin=subprocess.PIPE)
    isi=[diam(k,0,False) for k in range(N)]
    for j,dur,k in q:
        n=int(round(dur*FPS)); tetap=None
        for i in range(n):
            if j=='main':
                K.MULUT[0]=K.bentuk_mulut(k,i/FPS); isi[k]=diam(k,i/FPS,True); K.MULUT[0]=None
                f=K.halaman(isi,antara(k,1,K.ease((i/FPS-.3)/(dur-.9))*.5),k,1)
            elif j in ('masuk','keluar'):
                u=K.ease((i+1)/n); u=u if j=='masuk' else 1-u
                f=K.halaman(isi,antara(k,u,0 if j=='masuk' else .5),k,u)
            else:
                if tetap is None: tetap=K.halaman(isi,K.PENUH)
                f=tetap
            p.stdin.write(f.tobytes())
    p.stdin.close(); assert p.wait()==0
    print('durasi',round(t0,1))
def suara(path,w,T,vo):
    R=44100; x=np.zeros(int(R*T)); g=np.random.default_rng(5); ax=np.arange(len(x))/R
    def add(t,s):
        i=int(t*R); s=s[:max(0,len(x)-i)]; x[i:i+len(s)]+=s
    tt=lambda d: np.arange(int(R*d))/R
    halus=lambda s,n: np.convolve(s,np.ones(n)/n,'same')
    def whoosh(t,d,v): u=tt(d); add(t,halus(g.standard_normal(len(u)),18)*np.sin(np.pi*u/d)**2*v)
    def klakson(t,d,v=.13):
        u=tt(d); add(t,v*(np.sign(np.sin(2*np.pi*415*u))+np.sign(np.sin(2*np.pi*523*u)))*.5*np.minimum(1,(d-u)*30)*np.minimum(1,u*80))
    for k in range(N): whoosh(w[('masuk',k)],MASUK,.45); whoosh(w[('keluar',k)],KELUAR,.3)
    for k,dt in ((1,.5),(1,.75),(2,.35),(2,1.7),(2,1.95)): klakson(w[('main',k)]+dt,.18)
    mesin=halus(g.standard_normal(len(x)),260)*3.5*(1+.4*np.sin(2*np.pi*23*ax))           # deru jalan
    x+=mesin*np.clip((ax-w[('masuk',1)])/.4,0,1)*np.clip((w[('keluar',3)]+.3-ax)/.4,0,1)*.45
    for i,f in enumerate((523,659,784)):
        u=tt(.35); add(w[('main',4)]+1.6+i*.1,.16*np.sin(2*np.pi*f*u)*np.minimum(1,(.35-u)*12)*np.minimum(1,u*200))
    for k in range(N):
        i=int((w[('main',k)]+MULAI[k])*R); a=vo[k][:len(x)-i]
        g_=np.ones(len(x)); g_[i:i+len(a)]=.4; x*=g_; x[i:i+len(a)]+=a
    x=np.clip(x,-.98,.98); x[-R//3:]*=np.linspace(1,0,R//3)
    f=wave.open(path,'w'); f.setnchannels(1); f.setsampwidth(2); f.setframerate(R); f.writeframes((x*32767).astype(np.int16).tobytes()); f.close()
if __name__=='__main__':
    if sys.argv[1]=='--cek':
        isi=[diam(k,REP[k],True) for k in range(N)]
        cv2.imwrite(sys.argv[2],K.halaman(isi,(1080*.965/458,247,309),ukuran=(1080,1350)))
        cv2.imwrite('/tmp/penuh.png',K.halaman(isi,K.PENUH))
        cv2.imwrite('/tmp/besar.png',K.halaman(isi,antara(2,1,.5),2,1))
    else: main(sys.argv[1],sys.argv[2])
