"""Animasi bicara: python3 src/anim.py suara.wav hasil.mp4
Mulut mengikuti volume dan warna suara; kepala, rambut, alis, jenggot, dan kedip ikut bergerak."""
import os, re, sys, subprocess, tempfile, wave
from concurrent.futures import ThreadPoolExecutor
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from head import *
from faces import EY, BR, mouths, peye
FPS=30
def analyse(path,tmp):
    w16=os.path.join(tmp,'a.wav')
    subprocess.run(['ffmpeg','-v','error','-y','-i',path,'-ac','1','-ar','16000','-c:a','pcm_s16le',w16],check=True)
    f=wave.open(w16); x=np.frombuffer(f.readframes(f.getnframes()),np.int16).astype(float)/32768
    hop=16000//FPS; n=int(np.ceil(len(x)/hop))+int(.6*FPS)
    rms=np.zeros(n); cen=np.zeros(n)
    for i in range(n):
        s=x[i*hop:i*hop+1024]
        if len(s)<64: continue
        rms[i]=np.sqrt(np.mean(s**2)); m=np.abs(np.fft.rfft(s*np.hanning(len(s)))); fr=np.fft.rfftfreq(len(s),1/16000)
        cen[i]=(m*fr).sum()/(m.sum()+1e-9)
    return np.clip(rms/(np.percentile(rms[rms>0],92)+1e-9),0,1), cen
def shapes(o,cen):
    voiced=cen[o>.2]; lo,hi=np.percentile(voiced,[30,70]) if len(voiced) else (0,0)
    out=[]; last='tutup'; held=9
    for v,c in zip(o,cen):
        s='tutup' if v<.12 else 'I/E' if (v<.35 or c>hi) else 'O' if c<lo else 'A'
        if s!=last and held<2: s=last
        held=held+1 if s==last else 1; last=s; out.append(s)
    return out
def spring(target,k,damp):
    p=v=0.; out=[]
    for t in target:
        v+=(t-p)*k; v*=damp; p+=v; out.append(p)
    return np.array(out)
def motion(o):
    t=np.arange(len(o))/FPS
    env=np.convolve(o,np.ones(5)/5,'same')
    onset=np.clip(np.diff(env,prepend=0)*6,0,1)
    side=np.where((t//1.7)%2==0,1,-1)
    rot=spring(1.1*np.sin(2*np.pi*t/3.4)+side*onset*1.6,.10,.72)
    bob=spring(env*13,.22,.62)
    hair_r=spring(rot,.16,.80)-rot            # rambut menyusul kepala lalu memantul
    hair_y=spring(bob,.20,.76)-bob
    brow=spring(-np.clip((env-.55)*2.2,0,1)*16,.20,.65)
    return t,rot,bob,hair_r,hair_y,brow
SHIRT='M160 1200 C220 1150 290 1120 345 1095 C500 1060 850 1040 1010 1050 C1090 1075 1170 1110 1240 1160 L1260 1320 L140 1320Z'
def white(ds,w=80): return ''.join(P(d,'#fff','#fff',w) for d in ds)
EARS=G('telinga',ears)
NUM=re.compile(r'(-?\d+(?:\.\d+)?) (-?\d+(?:\.\d+)?)')
def sway(text,dx,dy):
    """Geser ujung rambut saja: bobot 0 di garis rambut (menempel), 1 di ujung luar."""
    def move(m):
        x,y=float(m[1]),float(m[2]); w=min(max((np.hypot(x-590,y-560)-370)/190,0),1)**1.5
        return f'{x+dx*w:.1f} {y+dy*w:.1f}'
    return re.sub(r' d="([^"]*)"',lambda a:' d="'+NUM.sub(move,a[1])+'"',text)
def frame(i,o,shape,M):
    t,rot,bob,hr,hy,brow=M
    head_t=f'translate(0 {bob[i]:.2f}) rotate({rot[i]:.2f} 600 1120)'
    dx=float(np.clip(hr[i]*6,-9,9)); dy=float(np.clip(hy[i]*.8,-6,6))
    R='rotate(11 590 700)'
    blink=any(0<=t[i]-b<.11 for b in (1.3,3.6,5.9,8.4,11.0,13.6,16.2))
    eye=peye(368,612,0,0,closed='shut',i='L')+peye(687,542,0,0,closed='shut',i='R') if blink else EY
    m=mouths[shape]
    if shape!='tutup':
        sy=0.6+0.55*min(o[i],1)
        m=f'<g transform="translate(562 862) rotate(-11) scale(1 {sy:.2f}) rotate(11) translate(-562 -862)">{m}</g>'
    jaw=f'translate(0 {o[i]*7:.2f})'
    br=f'<g transform="translate(0 {brow[i]:.2f})">{BR}</g>'
    breath=np.sin(2*np.pi*t[i]/3.8)*3
    shirt_t=f'translate(0 {breath:.2f})'
    hair_sticker=f'<g transform="{head_t}"><g transform="{R}">{sway(white([hair]),dx,dy)}{white([face,neck,earL,earR])}</g></g>'
    body=(hair_sticker
      +f'<g transform="{shirt_t}"><g transform="{R}"><g transform="rotate(-11 640 1220)">{white([SHIRT],60)}</g></g></g>'
      +f'<g transform="{head_t}"><g transform="{R}">{neckL}</g></g>'
      +f'<g transform="{shirt_t}"><g transform="{R}"><g transform="rotate(-11 640 1220)">{shirt}</g></g></g>'
      +f'<g transform="{head_t}"><g transform="{R}">{EARS}{faceL}<g transform="{jaw}">{beard}</g>{eye}{nose}{m}{must}{br}</g>'
      +f'<g transform="{R}">{sway(G("rambut",hairL),dx,dy)}</g></g>')
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920">'
      f'<rect width="1080" height="1920" fill="#FCF7EF"/><g transform="translate(540 960) scale(.9) translate(-600 -690)">{body}</g></svg>')
def main(wav,out):
    tmp=tempfile.mkdtemp(); o,cen=analyse(wav,tmp); sh=shapes(o,cen); M=motion(o)
    def one(i):
        p=os.path.join(tmp,f'{i:05d}.svg'); open(p,'w').write(frame(i,o,sh[i],M))
        subprocess.run(['rsvg-convert',p,'-o',p[:-3]+'png'],check=True)
    with ThreadPoolExecutor(2) as ex: list(ex.map(one,range(len(o))))
    subprocess.run(['ffmpeg','-v','error','-y','-framerate',str(FPS),'-i',os.path.join(tmp,'%05d.png'),'-i',wav,
      '-c:v','libx264','-crf','20','-preset','veryfast','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k',out],check=True)
    return tmp,sh
if __name__=='__main__':
    tmp,sh=main(sys.argv[1],sys.argv[2])
    from PIL import Image
    pick=[int(i) for i in np.linspace(5,len(sh)-25,6)]
    s=Image.new('RGB',(2160,1280))
    for n,i in enumerate(pick): s.paste(Image.open(os.path.join(tmp,f'{i:05d}.png')).resize((720,1280)).crop((0,320,360*1,960)) if False else Image.open(os.path.join(tmp,f'{i:05d}.png')).convert('RGB').resize((360,640)),(n*360,0))
    s.crop((0,0,2160,640)).save('/tmp/cek.png')
