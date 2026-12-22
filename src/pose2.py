"""Pose badan: acuan Studio ditracing, kepala diganti kepala v2 yang disetujui. python3 src/pose2.py"""
import cv2, numpy as np, re, os, sys, glob, tempfile, vtracer
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wajah2 import BASE, EKS, mulut
# nama: (tengah kedua pupil, jarak pupil, ekspresi)
POSE={'nunjuk':((467,290.5),84,'senyum'),'jempol':((383.5,237),69,'senyum'),'cangkir':((468,290),84,'netral'),
      'hp':((467.5,291),83,'netral'),'garuk':((583.5,347),95,'bingung'),'lari':((519.5,228),85,'panik'),'cucian':((467.5,291),84,'pasrah')}
HEAD_CUT=[(200,0),(1110,0),(1110,720),(1000,850),(940,960),(800,1062),(656,1092),(510,1062),(370,960),(300,850),(200,720)]
# bagian yang berada di depan kepala (tangan), tidak ikut dipotong
DEPAN={'garuk':[(300,250),(440,243),(468,256),(470,292),(466,312),(447,305),(432,300),(428,345),(437,348),(424,366),(404,418),(340,432),(300,360)]}
def baca(f):
    a=cv2.imread(f,cv2.IMREAD_UNCHANGED)
    if a.shape[2]==4: k=a[...,3:]/255.; a=(a[...,:3]*k+255*(1-k)).astype(np.uint8)
    return a
def bangun(n):
    mid,dist,eks=POSE[n]; im=baca(glob.glob(f'acuan/pose_{n}.*')[0]); H,W=im.shape[:2]
    s=dist/278; ke_img=lambda p:(s*(p[0]-656)+mid[0], s*(p[1]-592)+mid[1])
    white=(im.min(axis=2)>236).astype(np.uint8)
    cnt,lab,st,_=cv2.connectedComponentsWithStats(white,connectivity=4)
    edge=set(np.unique(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1]]))
    bg=[i for i in range(1,cnt) if i in edge or st[i][4]>250]   # latar, termasuk celah tertutup
    fg=(~np.isin(lab,bg)).astype(np.uint8)
    cut=np.zeros((H,W),np.uint8); cv2.fillPoly(cut,[np.array([ke_img(p) for p in HEAD_CUT],np.int32)],1)
    if n in DEPAN:
        d=np.zeros_like(cut); cv2.fillPoly(d,[np.array(DEPAN[n],np.int32)],1); cut&=1-d
    fg&=1-cut
    big=cv2.resize(cv2.bilateralFilter(im,7,30,7),None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC)
    m=cv2.resize(fg,(W*2,H*2),interpolation=cv2.INTER_NEAREST)
    big[m==0]=255
    rgba=cv2.cvtColor(big,cv2.COLOR_BGR2BGRA); rgba[...,3]=m*255
    with tempfile.TemporaryDirectory() as t:
        cv2.imwrite(t+'/i.png',rgba)
        vtracer.convert_file(t+'/i.png',t+'/o.svg',vtracer.Config(filter_speckle=8,color_precision=6,layer_difference=12,path_precision=2))
        paths=''.join(re.findall(r'<path[^>]*/>',open(t+'/o.svg').read()))
    cs,_=cv2.findContours(m,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_SIMPLE)
    clip=''.join('M'+' L'.join(f'{x} {y}' for x,y in c[:,0])+'Z' for c in cs if len(c)>2)
    e,b,mm,x=EKS[eks]
    tx,ty=ke_img((0,0))
    head=f'<g id="kepala" transform="translate({tx*2:.1f} {ty*2:.1f}) scale({s*2:.4f})">{BASE}{b}{e}{mulut(mm)}{x}</g>'
    body=f'<clipPath id="bdn"><path d="{clip}" clip-rule="evenodd"/></clipPath><g id="badan" clip-path="url(#bdn)">{paths}</g>'
    open(f'vektor/pose/bgz_pose_{n}_v2.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W*2} {H*2}">{head}{body}</svg>')
if __name__=='__main__':
    for n in POSE: bangun(n)
