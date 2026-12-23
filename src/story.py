"""Story IG 9:16 gaya feed dari pose v2 yang sudah ada. python3 src/story.py folder_keluaran"""
import os, sys, subprocess
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import komik3 as G
K=G.K; W,H=1080,1920; KREM,HITAM,LIME,ORANYE,BIRU=G.KREM,G.HITAM,G.LIME,G.ORANYE,G.BIRU
BLOK={'o':(ORANYE,'#fff'),'b':(BIRU,'#fff'),'l':(LIME,HITAM)}
PP,KL=G.PP,G.KL
def pas(font,teks,fs,maks=920): return min(fs,maks*100/font.getlength(teks))
def stiker(img,pose,tinggi,cx,atas):
    subprocess.run(['rsvg-convert','-h',str(tinggi),f'vektor/pose/bgz_pose_{pose}_v2.svg','-o','/tmp/pose.png'],check=True)
    a=cv2.imread('/tmp/pose.png',-1); h,w=a.shape[:2]
    lay=np.zeros((H,W,4),np.uint8); x=cx-w//2
    ys,ye,xs,xe=max(atas,0),min(atas+h,H),max(x,0),min(x+w,W)
    lay[ys:ye,xs:xe]=a[ys-atas:ye-atas,xs-x:xe-x]
    al=lay[...,3]; d=cv2.dilate(al,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(27,27)))
    for al_,warna in ((d,np.full_like(img,255)),(al,lay[...,:3])):
        m=cv2.merge([al_]*3)
        img=cv2.add(cv2.multiply(warna,m,scale=1/255),cv2.multiply(img,255-m,scale=1/255))
    return img
def buat(nama,pose,atas_teks,kunci,warna,opsi,ajak='balas story ini ya',latar=KREM):
    img=np.full((H,W,3),K.hexbgr(latar),np.uint8)
    s=f'<text x="70" y="220" {KL} font-size="54" fill="{HITAM}">@bapackgenz</text>'+G.coretan(940,205,1,44)+G.bintang(850,200,30)
    y=350
    for t in atas_teks:
        s+=f'<text x="540" y="{y}" text-anchor="middle" {PP} font-size="{pas(G.JUDUL,t,76):.0f}" fill="{HITAM}">{t}</text>'; y+=96
    fs=pas(G.JUDUL,kunci,104,880); bw=G.JUDUL.getlength(kunci)*fs/100+80; bg,tinta=BLOK[warna]
    s+=(f'<g transform="rotate(-2 540 {y+20})"><rect x="{540-bw/2}" y="{y-70}" width="{bw}" height="170" rx="28" fill="{bg}"/>'
        f'<text x="540" y="{y+15+fs*.35:.0f}" text-anchor="middle" {PP} font-size="{fs:.0f}" fill="{tinta}">{kunci}</text></g>')
    img=K.over(img,K.raster(s,W,H))
    img=stiker(img,pose,1480,540,y+110)
    # pilihan jawaban + ajakan (di atas area balas story)
    n=len(opsi); lebar=(940-(n-1)*24)/n; s=''
    fs=min(pas(G.JUDUL,o,54,lebar-40) for o in opsi)
    for i,o in enumerate(opsi):
        x=70+i*(lebar+24)
        s+=(f'<rect x="{x}" y="1490" width="{lebar}" height="140" rx="40" fill="#fff" stroke="{HITAM}" stroke-width="7"/>'
            f'<text x="{x+lebar/2}" y="{1560+fs*.35:.0f}" text-anchor="middle" {PP} font-size="{fs:.0f}" fill="{HITAM}">{o}</text>')
    s+=f'<rect x="270" y="1665" width="540" height="96" rx="22" fill="{KREM}" stroke="{HITAM}" stroke-width="5"/><text x="540" y="1730" text-anchor="middle" {KL} font-size="54" fill="{HITAM}">{ajak}</text>'
    img=K.over(img,K.raster(s,W,H))
    cv2.imwrite(f'{sys.argv[1]}/{nama}.jpg',img,[cv2.IMWRITE_JPEG_QUALITY,93])
    return img
STORY=[
 ('24des','cangkir',['Pagi libur,','yang duluan:'],'NGOPI ATAU MANDI?','o',['NGOPI','MANDI']),
 ('25des','jempol',['Camilan libur,','jujur aja:'],'TIM APA?','b',['GORENGAN','BUAH']),
 ('26des','garuk',['Siang gerah,','kipas di rumahmu'],'ANGKA BERAPA?','l',['SATU','DUA','TIGA']),
 ('27des','nunjuk',['Sarapan bubur,','kamu tim'],'DIADUK ATAU NGGAK?','o',['DIADUK','NGGAK']),
 ('28des','cucian',['Cucian kering','sudah numpuk:'],'LIPAT KAPAN?','b',['SEKARANG','NANTI AJA']),
 ('29des','hp',['Alarm pagi bunyi,','kamu'],'BANGUN ATAU TUNDA?','l',['BANGUN','5 MENIT LAGI']),
 ('30des','galon-penuh',['Olahraga bapak','minggu ini:'],'APA HAYO?','o',['JALAN','GALON','NIAT']),
 ('31des','lari',['Tahun 2026-mu','dalam'],'SATU KATA?','b',['CUKUP SATU KATA'],'balas story ini ya'),
 ('01jan','jempol',['Hari pertama 2027,','kondisimu:'],'GIMANA?','l',['NGANTUK','SEMANGAT','BIASA AJA']),
]
STORY2=[
 ('02jan','hp',['Sore akhir pekan,','enaknya:'],'NGAPAIN?','b',['REBAHAN','JALAN']),
 ('03jan','cangkir',['Teh sore,','kamu'],'TIM APA?','o',['ANGET','ES']),
 ('04jan','lari',['Sarapan','buru-buru:'],'PILIH MANA?','l',['ROTI','NASI GORENG']),
 ('05jan','garuk',['Hujan turun,','kamu'],'NGAPAIN?','b',['TIDUR','BIKIN MI']),
 ('06jan','cucian',['Cuma boleh','satu tugas:'],'PILIH MANA?','o',['CUCI PIRING','JEMUR']),
 ('07jan','nunjuk',['Sambal andalan','di rumahmu:'],'YANG MANA?','l',['TERASI','BAWANG']),
 ('08jan','jempol',['Jumat malam,','rencananya:'],'APA?','b',['NONTON','TIDUR CEPAT']),
]
if __name__=='__main__':
    os.makedirs(sys.argv[1],exist_ok=True)
    dua='2' in sys.argv[2:]
    hasil=[buat(*x) for x in (STORY2 if dua else STORY)]
    kecil=[cv2.resize(a,(324,576),interpolation=cv2.INTER_AREA) for a in hasil]
    while len(kecil)%5: kecil.append(np.full((576,324,3),255,np.uint8))
    cv2.imwrite(f"preview/ringkasan_story_{'2_8jan' if dua else '24des_1jan'}.jpg",np.vstack([np.hstack(kecil[:5]),np.hstack(kecil[5:])]))
