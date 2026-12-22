"""Tracing acuan badan (Studio) ke vektor berlapis. Jalankan dari akar repo: python3 src/trace.py"""
import cv2, numpy as np, re, os, vtracer, tempfile
im=cv2.imread('acuan/badan_acuan_b1ea2fd1.jpg')
im=cv2.resize(im,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC)
im=cv2.bilateralFilter(im,9,30,9)
H,W=im.shape[:2]
# latar: putih yang tersambung ke tepi
white=(im.min(axis=2)>232).astype(np.uint8)
_,lab=cv2.connectedComponents(white,connectivity=4)
edge=np.unique(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1]])
fg=(~(np.isin(lab,edge[edge>0]))).astype(np.uint8)
fg=cv2.morphologyEx(fg,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
def trace(mask):
    rgba=cv2.cvtColor(im,cv2.COLOR_BGR2BGRA); rgba[...,3]=mask*255
    with tempfile.TemporaryDirectory() as t:
        cv2.imwrite(t+'/i.png',rgba)
        vtracer.convert_file(t+'/i.png',t+'/o.svg',vtracer.Config(filter_speckle=8,color_precision=6,layer_difference=12,path_precision=2))
        return ''.join(re.findall(r'<path[^>]*/>',open(t+'/o.svg').read()))
def poly(pts):
    m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.array(pts)*2],1); return m
# titik dalam koordinat acuan asli (768 x 1376)
head=poly([(250,60),(520,60),(520,300),(455,342),(415,366),(353,366),(315,342),(250,300)])
armL=poly([(215,420),(204,560),(192,620),(185,680),(177,720),(171,760),(171,940),(40,940),(40,520),(120,420),(185,385)])
armR=poly([(554,420),(565,560),(577,620),(587,680),(592,720),(596,760),(596,940),(728,940),(728,520),(648,420),(584,385)])
parts={'kepala':head&fg,'lengan-kiri':armL&fg,'lengan-kanan':armR&fg}
parts['badan']=fg&(1-(head|armL|armR))
os.makedirs('vektor/badan',exist_ok=True)
svg=lambda b:f'<svg xmlns="http://www.w3.org/2000/svg" width="{W//2}" height="{H//2}" viewBox="0 0 {W} {H}">{b}</svg>'
layers={}
for k,m in parts.items():
    layers[k]=trace(m)
    open(f'vektor/badan/bgz_badan_{k}_v2.svg','w').write(svg(f'<g id="{k}">{layers[k]}</g>'))
full=''.join(f'<g id="{k}">{layers[k]}</g>' for k in ['badan','lengan-kiri','lengan-kanan','kepala'])
open('vektor/badan/bgz_badan_utuh_v2.svg','w').write(svg(full))
