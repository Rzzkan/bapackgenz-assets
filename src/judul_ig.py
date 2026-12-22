"""Pasang judul di atas ilustrasi Studio -> slide IG 1080x1350.
python3 src/judul_ig.py teks.json folder_gambar folder_hasil
teks.json: {"1-1": ["JUDUL BESAR", "kalimat di kotak"], ...}; gambar bernama <kunci>.png. Opsi tambahan di belakang: "potong_atas:0.3", "kiri_polos"."""
import json, os, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
F=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','font','ComicNeue-Bold.ttf')
W,H,INK=1080,1350,(27,16,12)
def bungkus(d,teks,font,lebar):
    baris=[]
    for kata in teks.split():
        coba=(baris[-1]+' '+kata) if baris else kata
        if baris and d.textlength(coba,font=font)<=lebar: baris[-1]=coba
        else: baris.append(kata)
    return baris
def muat(d,teks,besar,lebar,maks):
    for s in range(besar,30,-2):
        f=ImageFont.truetype(F,s); b=bungkus(d,teks,f,lebar)
        if len(b)<=maks and all(d.textlength(x,font=f)<=lebar for x in b): return f,b,s
def slide(src,judul,isi,out,opsi=()):
    a=Image.open(src).convert('RGBA'); bg=Image.new('RGBA',a.size,'white'); a=Image.alpha_composite(bg,a).convert('RGB')
    d0=ImageDraw.Draw(a)
    for o in opsi:
        if o.startswith('potong_atas:'): a=a.crop((0,int(a.height*float(o.split(':')[1])),a.width,a.height))
    # tinggi judul dihitung dulu, lalu gambar diatur supaya tidak tertutup
    y=44
    if judul: f,b,z=muat(d0,judul,104,W-120,3); y+=z*1.08*len(b)+18
    if isi: f,b,z=muat(d0,isi,60,W-200,3); y+=z*1.15*len(b)+40
    n=np.array(a); bg=np.median(n[:12].reshape(-1,3),0)
    baris=np.where((np.abs(n.astype(int)-bg).sum(2)>60).mean(1)>.02)[0]
    atas=int(baris[0]) if len(baris) else 0
    k=W/a.width if a.width>a.height else max(W/a.width,H/a.height)   # gambar melebar: pas lebar
    if (atas*k-(a.height*k-H))<y+20 and atas>12:            # kepala akan tertutup
        k=min(W/a.width if a.width*H>a.height*W else k,(H-y-24)/(a.height-atas))
    w,h=round(a.width*k),round(a.height*k); n=cv2.resize(n,(w,h),interpolation=cv2.INTER_LANCZOS4)
    if w>W: n=n[:,(w-W)//2:(w-W)//2+W]; w=W
    if h>H: n=n[h-H:]; h=H
    kiri=(W-w)//2
    tepi=n[:,-1:]
    n=cv2.copyMakeBorder(n,H-h,0,kiri,W-w-kiri,cv2.BORDER_REPLICATE)
    if 'kiri_polos' in opsi and kiri: n[H-h:,:kiri]=tepi      # sisi kiri ikut warna latar di tepi kanan
    a=Image.fromarray(n); d=ImageDraw.Draw(a); y=44
    if judul:
        f,b,s=muat(d,judul,104,W-120,3)
        for t in b:
            d.text((W/2,y),t,font=f,fill=INK,anchor='ma',stroke_width=9,stroke_fill='white'); y+=s*1.08
        y+=18
    if isi:
        f,b,s=muat(d,isi,60,W-200,3); lw=max(d.textlength(t,font=f) for t in b); th=s*1.15*len(b)+40
        d.rounded_rectangle([W/2-lw/2-36,y,W/2+lw/2+36,y+th],radius=36,fill='white',outline=INK,width=6)
        for i,t in enumerate(b): d.text((W/2,y+20+i*s*1.15),t,font=f,fill=INK,anchor='ma')
    a.save(out,quality=93)
if __name__=='__main__':
    teks,src,out=sys.argv[1:4]; os.makedirs(out,exist_ok=True)
    for k,(j,i,*o) in json.load(open(teks)).items():
        p=os.path.join(src,k+'.png')
        if os.path.exists(p): slide(p,j,i,os.path.join(out,k+'.jpg'),o)
