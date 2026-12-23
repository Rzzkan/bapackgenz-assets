"""Komik 3 Jan "Operasi kaos kaki sebelah" (layout C, diagonal zig-zag) dan
8 Jan "Bunyi misterius" (layout D, strip lebar + sisipan). Mesin gerak/suara dari komik_galon.
python3 src/komik_minggu2.py k3|k8 --cek halaman.png
python3 src/komik_minggu2.py k3|k8 folder_suara hasil.mp4"""
import os, sys, wave
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import komik_galon as KG
G,K,S=KG.G,KG.K,KG.S
KREM,HITAM,LIME,ORANYE,BIRU,KUNING=G.KREM,G.HITAM,G.LIME,G.ORANYE,G.BIRU,G.KUNING
def B(img,s): return K.bentuk(img,s)
def kotak(x,y,w,h,c,r=10): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}" stroke="{S}" stroke-width="7"/>'
def kaki(x,y,s,c=ORANYE):
    """kaos kaki, x,y = pojok kiri atas, tinggi ~170*s"""
    return (f'<g transform="translate({x} {y}) scale({s})"><path d="M20 0 H80 V90 L125 125 Q140 165 100 170 Q70 172 20 130Z" fill="{c}" stroke="{S}" stroke-width="9" stroke-linejoin="round"/>'
            '<path d="M24 22 H76 M24 42 H76" stroke="#fff" stroke-width="10"/></g>')
def orang(img,pose,eks,w,h,hx,hy,hw,t,goyang=.4):
    return K.tampil(img,K.orang(pose,eks,w,h,int(w*hx),int(h*hy),int(w*hw),K.kedip(t,1.2)),t,goyang)
def balon(img,w,h,t,b,baris,x,y,f,ekor=None,mulai=.25,fill='#fff'):
    if not b: return img
    return K.pop(img,K.balon(w,h,baris,int(w*x),int(h*y),int(h*f),(int(w*ekor[0]),int(h*ekor[1])) if ekor else None,fill),t,mulai)
# ================= 3 Jan =================
def a1(w,h,t,b):
    img=K.polos(w,h,'#0A2F8F','#2A55C4')
    img=B(img,f'<circle cx="{w*.82}" cy="{h*.27}" r="{h*.07}" fill="{KUNING}"/>'+G.bintang(w*.62,h*.37,24)+G.bintang(w*.9,h*.45,18)+K.lantai(w,h,h*.9,'#E8D7B4'))
    img=orang(img,'jempol','senyum',w,h,.45,.47,.21,t)
    return balon(img,w,h,t,b,['Besok semua','siap. Santai.'],.36,.15,.052,(.45,.32))
def a2(w,h,t,b):
    img=K.polos(w,h,ORANYE,'#FF9A52')
    img=B(img,K.ledakan(w*.5,h*.62,w*.5,w*.95,'#FFC07A',16))
    img=orang(img,'garuk','bingung',w,h,.5,.5,.25,t,.8)
    img=B(img,kaki(w*.72,h*.56,h/560,LIME))
    return balon(img,w,h,t,b,['Lho?!','Kok satu?'],.5,.17,.065,(.52,.33))
def a3(w,h,t,b):
    img=K.polos(w,h,'#BFD3FF','#E6EEFF')
    img=B(img,K.lantai(w,h,h*.62,'#E8D7B4')+kotak(w*.04,h*.4,w*.92,h*.2,'#C9773D')+kotak(w*.04,h*.3,w*.1,h*.3,'#A9602F')
        +kotak(w*.16,h*.36,w*.22,h*.09,'#fff',30)+kotak(w*.4,h*.38,w*.54,h*.1,BIRU,20)+kotak(w*.08,h*.6,w*.05,h*.13,'#A9602F')+kotak(w*.87,h*.6,w*.05,h*.13,'#A9602F'))
    img=orang(img,'hp','pasrah',w,h,.55,.8,.17,t,.3)
    return balon(img,w,h,t,b,['Bawah kasur:','nihil.'],.6,.16,.055,(.55,.68))
def a4(w,h,t,b):
    img=K.polos(w,h,LIME)
    img=B(img,K.lantai(w,h,h*.9,'#E8D7B4')+kotak(w*.5,h*.34,w*.45,h*.57,'#fff',24)+kotak(w*.5,h*.34,w*.45,h*.11,'#D9D3C7',24)
        +f'<circle cx="{w*.725}" cy="{h*.67}" r="{w*.17}" fill="#CFE9FF" stroke="{S}" stroke-width="14"/><circle cx="{w*.6}" cy="{h*.395}" r="12" fill="{ORANYE}" stroke="{S}" stroke-width="5"/>')
    img=orang(img,'garuk','pasrah',w,h,.28,.52,.19,t)
    return balon(img,w,h,t,b,['Mesin cuci:','nihil juga.'],.5,.17,.055,(.32,.36))
def a5(w,h,t,b):
    img=K.polos(w,h,'#16408F','#4C74C9')
    img=B(img,kotak(w*.55,h*.3,w*.38,h*.75,'#EAF6FF',20)+f'<path d="M{w*.55} {h*.48} h{w*.38} M{w*.55} {h*.68} h{w*.38}" stroke="{S}" stroke-width="7"/>'
        +f'<path d="M{w*.93} {h*.3} l{w*.1} {h*.05} v{h*.7} l{-w*.1} {h*.02}Z" fill="#D9D3C7" stroke="{S}" stroke-width="7"/>'+kotak(w*.62,h*.4,w*.09,h*.075,ORANYE)+kotak(w*.76,h*.59,w*.12,h*.085,LIME))
    img=orang(img,'garuk','bingung',w,h,.3,.53,.2,t)
    return balon(img,w,h,t,b,['Ngapain aku','cek kulkas?'],.5,.16,.055,(.35,.36),fill='#FFF1B8')
def a6(w,h,t,b):
    img=K.polos(w,h,KREM)
    img=B(img,K.ledakan(w*.5,h*.62,w*.55,w*1.1,'#FFE3A3',18))
    img=orang(img,'jempol','pasrah',w,h,.46,.46,.23,t)
    img=B(img,f'<g transform="rotate(-24 {w*.3} {h*.7})">{kaki(w*.22,h*.62,h/560)}</g>'+f'<path d="M{w*.14} {h*.62} l{-w*.07} {-h*.03} M{w*.13} {h*.69} l{-w*.08} 0" stroke="{S}" stroke-width="9" stroke-linecap="round"/>')
    img=balon(img,w,h,t,b,['Nempel di','kaosku.'],.5,.15,.058,(.34,.62))
    return balon(img,w,h,t,b,['Tamat.'],.76,.9,.055,mulai=1.4,fill='#FFF1B8')
# ================= 8 Jan =================
def mob(x,y,s,c=LIME): return KG.mobil(x,y,s,c,'AB')
def b1(w,h,t,b):      # strip: dilihat dari jendela mobil
    img=K.polos(w,h,'#BFD3FF','#E6EEFF')
    img=B(img,K.awan(w*.5,h*.05,.8,'#fff'))
    img=orang(img,'hp','bingung',w,h,.26,.5,.11,t,.5)
    img=B(img,f'<path fill-rule="evenodd" fill="{LIME}" stroke="{S}" stroke-width="9" d="M-20 -20 H{w+20} V{h+20} H-20Z M{w*.06} {h*.16} Q{w*.07} {h*.09} {w*.11} {h*.09} H{w*.86} Q{w*.93} {h*.09} {w*.95} {h*.2} L{w*.97} {h*.8} H{w*.04}Z"/>'
        f'<circle cx="{w*.14}" cy="{h*1.12}" r="{h*.38}" fill="none" stroke="{S}" stroke-width="30"/>')
    if b: img=K.pop(img,K.sfx(w,h,'KLOTAK!',int(w*.52),int(h*.66),int(h*.17),-8),t,.2)
    return balon(img,w,h,t,b,['Bunyi apa itu?'],.55,.28,.09,(.33,.46),mulai=.7)
def b2(w,h,t,b):      # sisipan: chat istri
    img=K.polos(w,h,'#D9D3C7')
    img=B(img,kotak(w*.04,h*.04,w*.92,h*.92,KREM,50)+kotak(w*.04,h*.04,w*.92,h*.16,BIRU,40)
        +f'<text x="{w*.5}" y="{h*.145}" text-anchor="middle" {G.PP} font-size="{h*.075}" fill="#fff">Istri</text>')
    return balon(img,w,h,t,b,['Jangan bilang','mobilnya rusak.'],.5,.52,.085,mulai=.3,fill='#FFF1B8')
def b3(w,h,t,b):      # strip: muka ahli
    img=K.polos(w,h,ORANYE,'#FF9A52')
    img=B(img,G.bintang(w*.08,h*.2,28)+G.bintang(w*.9,h*.75,22))
    img=orang(img,'nunjuk','netral',w,h,.28,.46,.12,t)
    return balon(img,w,h,t,b,['Hmm. Kayaknya','kaki-kaki.'],.68,.4,.11,(.4,.5))
def b4(w,h,t,b):      # strip: cek kap, ban, jok (tengah, di antara dua sisipan)
    img=K.polos(w,h,'#86A6EC','#BACBF4')
    img=B(img,K.lantai(w,h,h*.84,'#565B66')+KG.roda(w*.63,h*.84,h*.13))
    img=orang(img,'garuk','bingung',w,h,.49,.58,.11,t)
    for i,(kata,x) in enumerate((('KAP?',.14),('BAN?',.5),('JOK?',.84))):
        if b: img=K.pop(img,K.sfx(w,h,kata,int(w*x),int(h*.23),int(h*.15),-8+i*8),t,.3+i*.8)
    return img
def b5(w,h,t,b):      # sisipan: botol menggelinding
    img=K.polos(w,h,LIME)
    img=B(img,K.ledakan(w*.5,h*.62,w*.3,w*.6,'#E4F79A',14)+K.lantai(w,h,h*.78,'#565B66'))
    x=w*(.12+.42*K.ease(t/1.2)); rot=90+360*K.ease(t/1.2) if b else 90
    botol=(f'<g transform="translate({x} {h*.66}) rotate({rot:.0f})" stroke="{S}" stroke-width="8"><rect x="{-h*.075}" y="{-h*.17}" width="{h*.15}" height="{h*.34}" rx="30" fill="#8ED0FF"/>'
           f'<rect x="{-h*.04}" y="{-h*.23}" width="{h*.08}" height="{h*.06}" rx="6" fill="{BIRU}"/></g>')
    img=K.over(img,K.raster(botol,w,h))
    return balon(img,w,h,t,b,['Walah.','Botol minum.'],.56,.22,.09,mulai=.5)
def b6(w,h,t,b):      # sisipan: beres
    img=K.polos(w,h,KREM)
    img=B(img,G.bintang(w*.12,h*.5,26)+G.bintang(w*.88,h*.62,20))
    img=orang(img,'jempol','senyum',w,h,.45,.55,.22,t)
    img=balon(img,w,h,t,b,['Sudah diperbaiki.','Gratis.'],.5,.18,.075,(.47,.38))
    return img
def R(x0,y0,x1,y1): return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
KOMIK={
 'k3':dict(panel=[a1,a2,a3,a4,a5,a6],
   poly=[[(18,17),(270,17),(214,205),(18,205)],[(284,17),(476,17),(476,205),(228,205)],
         [(18,219),(214,219),(270,403),(18,403)],[(228,219),(476,219),(476,403),(284,403)],
         [(18,417),(270,417),(214,601),(18,601)],[(284,417),(476,417),(476,601),(228,601)]],
   bicara={0,1,4,5}),
 'k8':dict(panel=[b1,b2,b3,b4,b5,b6],
   poly=[R(18,17,476,205),R(336,104,466,232),R(18,219,476,403),R(18,417,476,601),R(30,498,190,590),R(324,478,466,590)],
   bicara={2}),
}
def pasang(n):
    k=KOMIK[n]; N=len(k['panel'])
    K.POLY=k['poly']
    K.BOX=[(min(x for x,y in p),min(y for x,y in p),max(x for x,y in p),max(y for x,y in p)) for p in K.POLY]
    K.ZOOM=[min(1010/(x1-x0),1500/(y1-y0)) for x0,y0,x1,y1 in K.BOX]
    K.UK=[(int(round((x1-x0)*z)),int(round((y1-y0)*z))) for (x0,y0,x1,y1),z in zip(K.BOX,K.ZOOM)]
    K.CTR=[((x0+x1)/2,(y0+y1)/2) for x0,y0,x1,y1 in K.BOX]
    KG.PANEL=k['panel']; KG.N=N; KG.BICARA=k['bicara']
    KG.DUR=[2.4]*N; KG.MULAI=[.3]*N; KG.REP=[2.6]*N
    def antara(i,u,v=0):
        z=K.ZOOM[i]; s=K.S0*(z/K.S0)**u; a=(1-K.S0/s)/(1-K.S0/z); cx,cy=K.CTR[i]
        return (s,K.CX+(cx-K.CX)*a,K.CY+(cy-K.CY)*a)
    KG.antara=antara
    KG.suara=lambda path,w,T,vo:suara(n,path,w,T,vo)
    return N
def suara(n,path,w,T,vo):
    R_=44100; x=np.zeros(int(R_*T)); g=np.random.default_rng(5)
    tt=lambda d: np.arange(int(R_*d))/R_
    halus=lambda s,m: np.convolve(s,np.ones(m)/m,'same')
    def add(t,s):
        i=int(t*R_); s=s[:max(0,len(x)-i)]; x[i:i+len(s)]+=s
    def whoosh(t,d,v): u=tt(d); add(t,halus(g.standard_normal(len(u)),18)*np.sin(np.pi*u/d)**2*v)
    def nada(t,f,d=.3,v=.15):
        u=tt(d); add(t,v*np.sin(2*np.pi*f*u)*np.minimum(1,(d-u)*12)*np.minimum(1,u*200))
    for k in range(KG.N): whoosh(w[('masuk',k)],KG.MASUK,.45); whoosh(w[('keluar',k)],KG.KELUAR,.3)
    if n=='k8':
        u=tt(.18); klotak=halus(g.standard_normal(len(u)),6)*np.exp(-u*25)*1.3
        for dt in (.15,.45): add(w[('main',0)]+dt,klotak)
        nada(w[('main',1)]+.2,880,.15); nada(w[('main',1)]+.34,1175,.2)
        for dt in (.1,.5,.9): add(w[('main',4)]+dt,klotak*.6)
    else:
        nada(w[('main',1)]+.1,392,.2); nada(w[('main',1)]+.3,311,.35)
    for i,f in enumerate((523,659,784)): nada(w[('main',KG.N-1)]+1.5+i*.1,f,.35)
    for k in range(KG.N):
        i=int((w[('main',k)]+KG.MULAI[k])*R_); a=vo[k][:len(x)-i]
        g_=np.ones(len(x)); g_[i:i+len(a)]=.4; x*=g_; x[i:i+len(a)]+=a
    x=np.clip(x,-.98,.98); x[-R_//3:]*=np.linspace(1,0,R_//3)
    f=wave.open(path,'w'); f.setnchannels(1); f.setsampwidth(2); f.setframerate(R_); f.writeframes((x*32767).astype(np.int16).tobytes()); f.close()
if __name__=='__main__':
    n=sys.argv[1]; N=pasang(n)
    if sys.argv[2]=='--cek':
        isi=[KG.diam(k,KG.REP[k],True) for k in range(N)]
        cv2.imwrite(sys.argv[3],K.halaman(isi,(1080*.965/458,247,309),ukuran=(1080,1350)))
    else: KG.main(sys.argv[2],sys.argv[3])
