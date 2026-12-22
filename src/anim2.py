"""Animasi bicara v2 (wajah Studio + badan v2): python3 src/anim2.py suara.wav hasil.mp4"""
import os, re, sys, subprocess, tempfile
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from anim import analyse, shapes, motion, FPS
from wajah2 import *
OW,OH=1080,1920; BG=(239,247,252)
# koordinat badan (2x) -> layar
S=1.6; TX,TY=540-767*S,300-214*S
# koordinat kepala -> badan (telinga & puncak rambut disamakan)
HS=426/883; HX,HY=767-655*HS,214-45*HS
K=HS*S; PAD=60
hw,hh=int(W*K)+2*PAD,int(H*K)+2*PAD
def raster(body,w,h,tf):
    with tempfile.TemporaryDirectory() as t:
        open(t+'/a.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}"><g transform="{tf}">{body}</g></svg>')
        subprocess.run(['rsvg-convert',t+'/a.svg','-o',t+'/a.png'],check=True)
        a=cv2.imread(t+'/a.png',cv2.IMREAD_UNCHANGED)
    a[...,:3]=(a[...,:3].astype(np.uint16)*a[...,3:]//255).astype(np.uint8)   # premultiply
    return a
def over(dst,src): return cv2.add(src[...,:dst.shape[2]],cv2.multiply(dst,cv2.merge([255-src[...,3]]*dst.shape[2]),scale=1/255))
TF=f'translate({PAD} {PAD}) scale({K})'
base=raster(BASE,hw,hh,TF)
cache={}
def head(shape,h,blink,brow):
    key=(shape,h,blink,brow)
    if key not in cache:
        e=eyes(mode='shut') if blink else eyes()
        cache[key]=over(base,raster(brows(brow,brow)+e+mulut(shape,h),hw,hh,TF))
    return cache[key]
part=lambda k: re.search(r'<svg[^>]*>(.*)</svg>',open(f'vektor/badan/bgz_badan_{k}_v2.svg').read(),re.S).group(1)
body=raster(part('badan')+part('lengan-kiri')+part('lengan-kanan'),OW,OH,f'translate({TX} {TY}) scale({S})')
# sambungan leher ke kerah (di belakang kepala)
nx0,nx1=HX+392*HS,HX+903*HS
neck=raster(f'<rect x="{nx0}" y="660" width="{nx1-nx0}" height="130" fill="{SKIN}"/>'+P(f'M{nx0} 660 L{nx0} 750 M{nx1} 660 L{nx1} 750',stroke=LINE,w=7),OW,OH,f'translate({TX} {TY}) scale({S})')
# medan gerak dalam koordinat kepala
yy,xx=np.mgrid[0:hh,0:hw].astype(np.float32); ax,ay=(xx-PAD)/K,(yy-PAD)/K
hair_w=(np.clip((np.hypot(ax-655,ay-520)-300)/170,0,1)**1.5*np.clip((520-ay)/130,0,1)).astype(np.float32)   # 0 di pangkal, 1 di ujung
jaw_w=(np.exp(-(((ax-658)/190)**2))*np.clip((ay-850)/90,0,1)*np.clip((1150-ay)/110,0,1)).astype(np.float32)
NECK=(HX*S+TX+655*K, HY*S+TY+1010*K)
def frame(i,o,shape,M):
    t,rot,bob,hr,hy,brow=M
    blink=any(0<=t[i]-b<.11 for b in (1.3,3.6,5.9,8.4,11.0,13.6,16.2))
    h=1.0 if shape=='tutup' else round((0.6+0.55*min(o[i],1))*10)/10
    lay=head(shape,h,blink,int(round(brow[i]*1.3)))
    dx=float(np.clip(hr[i]*9,-14,14))*K; dy=float(np.clip(hy[i]*1.2,-9,9))*K; jaw=float(o[i])*10*K
    lay=cv2.remap(lay,xx-dx*hair_w,yy-dy*hair_w-jaw*jaw_w,cv2.INTER_LINEAR)
    # putar di pangkal leher, lalu pindah ke posisi di layar
    A=cv2.getRotationMatrix2D((PAD+655*K,PAD+1010*K),-float(rot[i])*.8,1.0)
    A[0,2]+=NECK[0]-(PAD+655*K); A[1,2]+=NECK[1]-(PAD+1010*K)+float(bob[i])*.6
    img=np.full((OH,OW,3),BG,np.uint8)
    breath=float(np.sin(2*np.pi*t[i]/3.8))*3
    shift=lambda im_: cv2.warpAffine(im_,np.float32([[1,0,0],[0,1,breath]]),(OW,OH))
    img=over(img,shift(neck))
    img=over(img,cv2.warpAffine(lay,A,(OW,OH),flags=cv2.INTER_LINEAR))
    b=shift(body)
    return over(img,b)
def main(wav,out):
    tmp=tempfile.mkdtemp(); o,cen=analyse(wav,tmp); sh=shapes(o,cen); M=motion(o)
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{OW}x{OH}','-framerate',str(FPS),'-i','-','-i',wav,
        '-c:v','libx264','-crf','19','-preset','veryfast','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k',out],stdin=subprocess.PIPE)
    pick={int(i) for i in np.linspace(5,len(sh)-25,5)}; keep=[]
    for i in range(len(o)):
        f=frame(i,o,sh[i],M); p.stdin.write(f.tobytes())
        if i in pick: keep.append(cv2.resize(f,(432,768)))
    p.stdin.close(); assert p.wait()==0
    cv2.imwrite('/tmp/cek.png',np.hstack(keep))
if __name__=='__main__': main(sys.argv[1],sys.argv[2])
