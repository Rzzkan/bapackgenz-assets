"""Klip tes 10 detik "sprint jemuran": python3 src/klip_jemuran.py hasil.mp4"""
import os, re, sys, subprocess, tempfile, wave
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wajah2 import BASE, EKS, eyes, mulut
from pose2 import POSE
from properti import TIANG, BAJU
FPS=30; N=300; W,H=1080,1920; SS=0.75
def raster(svg):
    with tempfile.TemporaryDirectory() as t:
        open(t+'/a.svg','w').write(svg); subprocess.run(['rsvg-convert',t+'/a.svg','-o',t+'/a.png'],check=True)
        a=cv2.imread(t+'/a.png',cv2.IMREAD_UNCHANGED)
    a[...,:3]=(a[...,:3].astype(np.uint16)*a[...,3:]//255).astype(np.uint8); return a
def doc(w,h,body): return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}">{body}</svg>'
def over(d,s): return cv2.add(s[...,:d.shape[2]],cv2.multiply(d,cv2.merge([255-s[...,3]]*d.shape[2]),scale=1/255))
# ---------- latar ----------
bgsvg=open('vektor/latar/bgz_latar_teras_v1.svg').read()
bw,bh=map(int,re.search(r'width="(\d+)" height="(\d+)"',bgsvg).groups())
bg=raster(bgsvg.replace(f'width="{bw}" height="{bh}"',f'width="1080" height="{round(bh*1080/bw)}"',1))[...,:3]
top=H-bg.shape[0]
sky=bg[25,25].copy(); bg[:40][(np.abs(bg[:40].astype(int)-sky).sum(2)<40)]=sky
BG=np.vstack([np.full((top,W,3),sky,np.uint8),bg])
# ---------- sprite pose ----------
def sprite(n,cermin=False):
    s=open(f'vektor/pose/bgz_pose_{n}_v2.svg').read()
    w,h=map(int,re.search(r'width="(\d+)" height="(\d+)"',s).groups())
    body=s[s.index('<clipPath id="bdn">'):s.rindex('</svg>')]
    cw,ch=int(w*SS),int(h*SS)
    flip=f'translate({2*POSE[n][0][0]*2} 0) scale(-1 1)' if cermin else ''
    b=raster(doc(cw,ch,f'<g transform="scale({SS/2})"><g transform="{flip}">{body}</g></g>'))
    mid,dist,_=POSE[n]; k=dist/278*SS
    return {'body':b,'size':(cw,ch),'k':k,'org':((mid[0]-656*dist/278)*SS,(mid[1]-592*dist/278)*SS),'heads':{},'mid':mid}
def kepala(sp,eks,kedip):
    key=(eks,kedip)
    if key not in sp['heads']:
        e,b,m,x=EKS[eks]
        if kedip: e=eyes(mode='shut')
        k=sp['k']; sp['heads'][key]=raster(doc(int(1312*k)+40,int(1199*k)+40,f'<g transform="translate(20 20) scale({k})">{BASE}{b}{e}{mulut(m)}{x}</g>'))
    return sp['heads'][key]
def pose(sp,eks,t,goyang=1.0,kedip=False):
    """Gambar karakter utuh: kepala bergoyang di pangkal leher, ujung rambut menyusul."""
    lay=kepala(sp,eks,kedip); hh,hw=lay.shape[:2]; k=sp['k']
    if 'medan' not in sp:
        yy,xx=np.mgrid[0:hh,0:hw].astype(np.float32); ax,ay=(xx-20)/k,(yy-20)/k
        w=(np.clip((np.hypot(ax-655,ay-520)-300)/170,0,1)**1.5*np.clip((520-ay)/130,0,1)).astype(np.float32)
        sp['medan']=(xx,yy,w)
    xx,yy,w=sp['medan']
    dx=float(np.sin(t*9-1.2))*9*k*goyang; dy=float(np.sin(t*14-1))*6*k*goyang
    lay=cv2.remap(lay,xx-dx*w,yy-dy*w,cv2.INTER_LINEAR)
    piv=(20+655*k,20+1010*k); A=cv2.getRotationMatrix2D(piv,float(np.sin(t*5))*1.6*goyang,1)
    A[0,2]+=sp['org'][0]-20; A[1,2]+=sp['org'][1]-20+float(np.sin(t*7))*3*goyang
    head=cv2.warpAffine(lay,A,sp['size'])
    return over(head,sp['body'])
def taruh(img,spr,x,y,sc,anchor):
    """anchor = titik kaki pada gambar pose asli."""
    f=sc/SS; M=np.float32([[f,0,x-anchor[0]*sc],[0,f,y-anchor[1]*sc]])
    return over(img,cv2.warpAffine(spr,M,(W,H),flags=cv2.INTER_LINEAR))
P={n:sprite(n) for n in ['hp','lari','cucian']}; P['lari2']=sprite('lari',cermin=True)
KAKI={'hp':(468,1610),'lari':(520,1455),'lari2':(520,1455),'cucian':(468,1610)}
# ---------- jemuran ----------
J=lambda body: raster(f'<svg xmlns="http://www.w3.org/2000/svg" width="884" height="832" viewBox="-20 0 680 640">{body}</svg>')
tiang=J(TIANG); baju=[J(b) for b in BAJU]; JPOS=(230,1100)
def jemuran(img,n_baju,t,angin):
    at=lambda s,ang,px: cv2.warpAffine(s,(lambda A:(A.__setitem__((0,2),A[0,2]+JPOS[0]),A.__setitem__((1,2),A[1,2]+JPOS[1]),A)[2])(cv2.getRotationMatrix2D((px*1.3,117),ang,1)),(W,H))
    img=over(img,at(tiang,0,340))
    px=[137,279,412,563,207]
    for i in range(len(baju)):
        if i<n_baju: img=over(img,at(baju[i],float(np.sin(t*3+i))*angin,px[i]))
    return img
# ---------- teks ----------
def teks(t1,t2=''):
    lines=[l for l in (t1,t2) if l]; h=110*len(lines)+50
    body=f'<rect x="90" y="8" width="900" height="{h}" rx="44" fill="#FFF8EC" stroke="#1B100C" stroke-width="9"/>'
    body+=''.join(f'<text x="540" y="{108+i*108}" text-anchor="middle" font-family="sans-serif" font-weight="bold" font-size="76" fill="#1B100C">{l}</text>' for i,l in enumerate(lines))
    return raster(doc(1080,h+20,body))
CAP=[(0.2,2.6,teks('Baru mau santai...')),(2.9,4.1,teks('LHO, HUJAN?!')),(4.2,7.7,teks('JEMURANKU!!')),(8.0,10.0,teks('Jemuran aman.','Aku yang basah.'))]
rng=np.random.default_rng(3); drops=rng.uniform([0,0],[W+200,H],(520,2))
def hujan(img,t,kuat):
    if kuat<=0: return img
    o=img.copy()
    for i,(x,y) in enumerate(drops[:int(len(drops)*kuat)]):
        yy=(y+t*(1700+(i%5)*160))%H; xx=(x-t*260)%(W+200)-100
        cv2.line(o,(int(xx),int(yy)),(int(xx-9),int(yy+48)),(255,236,214),3,cv2.LINE_AA)
    return cv2.addWeighted(o,.7,img,.3,0)
def awan(img,m):
    if m<=0: return img
    y=int(-220+360*m)
    for dx,dy,r in [(60,0,150),(260,-50,190),(470,10,150),(660,-40,200),(880,0,170),(1050,-30,150)]:
        cv2.circle(img,(dx,y+dy),r,(128,112,104),-1,cv2.LINE_AA)
    cv2.rectangle(img,(0,0),(W,max(0,y-40)),(128,112,104),-1); return img
ease=lambda a: (lambda x:x*x*(3-2*x))(min(max(a,0),1))
def frame(i):
    t=i/FPS
    mendung=ease((t-2.4)/1.0); rain=0 if t<2.8 else min(1,.18+(t-2.8)/4)
    img=BG.copy()
    if mendung: img=cv2.addWeighted(img,1-.34*mendung,np.full_like(img,(120,90,70)),.34*mendung,0)
    img=awan(img,mendung)
    nb=5 if t<6.3 else max(0,5-int((t-6.3)/.27)-1)
    kedip=any(0<=t-b<.11 for b in (0.9,2.1,8.9))
    if t<4.1:
        img=jemuran(img,nb,t,2+6*mendung)
        eks='netral' if t<2.9 else 'panik'
        loncat=max(0,np.sin((t-2.9)*np.pi/.35))*40 if 2.9<=t<3.25 else 0
        img=taruh(img,pose(P['hp'],eks,t,.35 if t<2.9 else 1,kedip and t<2.9),250,1500-loncat,.62,KAKI['hp'])
        z=1+.55*ease((t-2.9)/.35)*(1-ease((t-3.85)/.25))
        if z>1.001: img=cv2.warpAffine(img,np.float32([[z,0,0],[0,z,800*(1-z)]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
    elif t<7.8:
        lari='lari' if (i//5)%2==0 else 'lari2'
        u=ease((t-4.1)/2.0); x=260+400*u; y=1520+350*u - abs(np.sin(t*np.pi*FPS/5))*40; sc=.60+.18*u
        if t>=6.3: x=660+float(np.sin(t*7))*190      # bolak-balik memungut baju
        img=jemuran(img,nb,t,9)
        for k in range(3):
            if t<6.3:
                px,py=int(x-190-k*75-(i%5)*9),int(1520+350*u-20+k*8)
                cv2.circle(img,(px,py),34-k*8,(196,208,220),-1,cv2.LINE_AA); cv2.circle(img,(px,py),34-k*8,(12,16,27),4,cv2.LINE_AA)
        img=taruh(img,pose(P[lari],'panik',t,1.6),x,y,sc,KAKI[lari])
    else:
        u=ease((t-7.8)/.3)
        img=jemuran(img,0,t,0)
        eks='pasrah' if t<9.0 else 'senyum'
        img=taruh(img,pose(P['cucian'],eks,t,.5,kedip),540,1890+(1-u)*120,.86,KAKI['cucian'])
    img=hujan(img,t,rain)
    if 2.75<=t<2.85 or 2.95<=t<3.0: img=cv2.addWeighted(img,.35,np.full_like(img,255),.65,0)   # kilat
    for a,b,c in CAP:
        if a<=t<b:
            s=.85+.15*ease((t-a)/.15); M=np.float32([[s,0,540*(1-s)],[0,s,170]])
            img=over(img,cv2.warpAffine(c,M,(W,H)))
    return img
# ---------- suara ----------
def suara(path):
    R=44100; T=N/FPS; x=np.zeros(int(R*T)); g=np.random.default_rng(5)
    def add(t,s):
        i=int(t*R); s=s[:max(0,len(x)-i)]; x[i:i+len(s)]+=s
    tt=lambda d: np.arange(int(R*d))/R
    for st in (0.25,0.5,1.3,1.55,2.0):   # kicau burung
        u=tt(.14); add(st,.12*np.sin(2*np.pi*(3200*u+5000*u*u))*np.sin(np.pi*u/.14))
    n=g.standard_normal(len(x)); n=n-np.convolve(n,np.ones(6)/6,'same')
    env=np.clip((np.arange(len(x))/R-2.8)/3.5,0,1)*.13+(np.arange(len(x))/R>2.8)*.04
    x+=n*env
    u=tt(1.6); add(2.75,np.convolve(g.standard_normal(len(u)),np.ones(220)/220,'same')*np.exp(-u*2.2)*7)   # petir
    u=tt(.25); add(2.92,.3*np.sin(2*np.pi*(350*u+1500*u*u))*(1-u/.25))       # kaget
    for k in range(int(3.6*FPS/5)):      # langkah
        u=tt(.09); add(4.1+k*5/FPS,.55*np.sin(2*np.pi*(110-300*u)*u)*np.exp(-u*40))
    for k in range(5):                    # baju diambil
        u=tt(.08); add(6.57+k*.27,.3*np.sin(2*np.pi*(600+4000*u)*u)*np.sin(np.pi*u/.08))
    for k,f in enumerate((392,370,349,330)):   # "wah wah waaah"
        u=tt(.22 if k<3 else .7); add(8.1+k*.24,.2*np.sin(2*np.pi*f*u+2*np.sin(2*np.pi*6*u))*np.minimum(1,(u[-1]-u)*12))
    x=np.clip(x,-.98,.98); x[-R//5:]*=np.linspace(1,0,R//5)
    w=wave.open(path,'w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((x*32767).astype(np.int16).tobytes()); w.close()
def main(out):
    tmp=tempfile.mkdtemp(); suara(tmp+'/s.wav')
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-framerate',str(FPS),'-i','-','-i',tmp+'/s.wav',
        '-c:v','libx264','-crf','20','-preset','veryfast','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k',out],stdin=subprocess.PIPE)
    for i in range(N): p.stdin.write(frame(i).tobytes())
    p.stdin.close(); assert p.wait()==0
if __name__=='__main__':
    if sys.argv[1]=='--cek':
        cv2.imwrite('/tmp/cek.png',np.hstack([cv2.resize(frame(int(t*FPS)),(360,640)) for t in (1.0,3.4,5.0,5.9,6.9,9.3)]))
    else: main(sys.argv[1])
