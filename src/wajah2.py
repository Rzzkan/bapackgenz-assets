"""Wajah v2 (gaya Studio): dasar hasil tracing + alis, mata, mulut berlapis. python3 src/wajah2.py"""
import cv2, numpy as np, re, os, tempfile, vtracer
im=cv2.imread('acuan/kepala_acuan_3e40551b.png',cv2.IMREAD_UNCHANGED)
if im.shape[2]==4:   # latar transparan dijadikan putih dulu
    a_=im[...,3:].astype(np.float32)/255; im=(im[...,:3]*a_+255*(1-a_)).astype(np.uint8)
H,W=im.shape[:2]
SKIN_BGR=(128,179,246); SKIN='#F6B380'; SHADE='#CA835A'; LINE='#0F0B0A'; LIP='#CC865C'; BROW='#2E2620'
def poly(pts):
    m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.array(pts,np.int32)],255); return m
box=lambda x0,y0,x1,y1: poly([(x0,y0),(x1,y0),(x1,y1),(x0,y1)])
dark=(im.max(axis=2)<105).astype(np.uint8)*255
k=lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
browL=dark&box(392,440,596,522); browR=dark&box(712,440,922,522)
eyeM=box(424,552,594,624)|box(720,552,890,624)
mouthM=poly([(588,802),(724,802),(776,826),(784,856),(530,856),(538,826)])|box(600,872,716,914)
erase=cv2.dilate(browL|browR,k(9))|eyeM|mouthM
base=im.copy(); base[erase>0]=SKIN_BGR
white=(base.min(axis=2)>232).astype(np.uint8)
_,lab=cv2.connectedComponents(white,connectivity=4)
edge=np.unique(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1]])
alpha=(~np.isin(lab,edge[edge>0])).astype(np.uint8)*255
rgba=cv2.cvtColor(base,cv2.COLOR_BGR2BGRA); rgba[...,3]=alpha
with tempfile.TemporaryDirectory() as t:
    cv2.imwrite(t+'/i.png',rgba)
    vtracer.convert_file(t+'/i.png',t+'/o.svg',vtracer.Config(filter_speckle=6,color_precision=6,layer_difference=12,path_precision=2))
    BASE=''.join(re.findall(r'<path[^>]*/>',open(t+'/o.svg').read()))
def P(d,fill='none',stroke='none',w=0,extra=''):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'
def outline(mask):
    cs,_=cv2.findContours(mask,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    d=''
    for c in cs:
        if cv2.contourArea(c)<60: continue
        c=cv2.approxPolyDP(c,1.4,True)[:,0]; d+='M'+' L'.join(f'{x} {y}' for x,y in c)+'Z'
    return d
BL,BR_=outline(browL),outline(browR)
cs,_=cv2.findContours(alpha,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
BASE=('<clipPath id="siluet"><path d="'+''.join('M'+' L'.join(f'{x} {y}' for x,y in c[:,0])+'Z' for c in cs if cv2.contourArea(c)>500)
      +'"/></clipPath><g clip-path="url(#siluet)">'+BASE+'</g>')
def brows(dl=0,dr=0,al=0,ar=0):   # turun(+)/naik(-), dan putaran derajat
    return (f'<g transform="translate(0 {dl}) rotate({al} 494 482)">{P(BL,BROW,LINE,4)}</g>'
            f'<g transform="translate(0 {dr}) rotate({ar} 817 482)">{P(BR_,BROW,LINE,4)}</g>')
EYES=((508,592,517,1),(806,592,795,-1))   # pusat mata, x iris, arah sudut luar
def eye(i,open_=1.0,iris=1.0,look=(0,0),mode=''):
    cx,cy,ix,s=EYES[i]; o=cx-s*70; n=cx+s*66
    if mode=='shut':  return P(f'M{o} {cy} Q{cx} {cy+24} {n} {cy}',stroke=LINE,w=11)
    if mode=='happy': return P(f'M{o} {cy+10} Q{cx} {cy-30} {n} {cy+10}',stroke=LINE,w=12)
    top=cy-44*open_; bot=cy+34*min(open_,1.15)
    d=f'M{o} {cy+2} Q{cx} {top-12} {n} {cy+4} Q{cx} {bot+14} {o} {cy+2}Z'
    cid=f'c{i}'
    return (f'<clipPath id="{cid}"><path d="{d}"/></clipPath>'+P(d,'#F7E1D0')
      +f'<g clip-path="url(#{cid})"><circle cx="{ix+look[0]}" cy="{cy+look[1]}" r="{30*iris}" fill="#17110F"/>'
      +f'<circle cx="{ix+look[0]-9*iris}" cy="{cy+look[1]-10*iris}" r="{6*iris}" fill="#fff"/></g>'
      +P(f'M{o-s*4} {cy+4} Q{cx} {top-12} {n+s*4} {cy+5}',stroke=LINE,w=11))
def eyes(**kw): return eye(0,**kw)+eye(1,**kw)
def lips(d_top,d_line,d_under=True):
    return P(d_top,LIP)+P(d_line,stroke=LINE,w=9)+(P('M612 884 Q658 892 704 882',stroke=LINE,w=7)+P('M622 892 Q660 912 698 890Z',SHADE) if d_under else '')
def buka(d,teeth=True,tongue=True,cid='m'):
    s=f'<clipPath id="{cid}"><path d="{d}"/></clipPath>'+P(d,'#5A2320')+f'<g clip-path="url(#{cid})">'
    if teeth: s+=P('M540 800 L776 800 L776 844 Q658 854 540 844Z','#FDF6EE')
    if tongue: s+='<ellipse cx="658" cy="916" rx="62" ry="32" fill="#C9655A"/>'
    return s+'</g>'+P(d,stroke=LINE,w=9)
def mulut(n,h=1.0):
    """h = seberapa lebar terbuka (dipakai saat bicara)."""
    if n=='tutup': return lips('M584 832 Q620 804 658 814 Q696 804 732 832Z','M544 836 Q560 848 590 838 Q658 830 726 838 Q756 848 772 834')
    if n=='senyum': return lips('M580 838 Q620 810 658 820 Q696 810 736 838Z','M540 826 Q568 848 590 846 Q658 868 726 846 Q750 848 776 824')
    if n=='datar': return lips('M590 834 Q624 812 658 820 Q692 812 726 834Z','M566 850 Q658 826 750 850')
    g=lambda y: 838+(y-838)*h
    top=lambda a,b,y: P(f'M{a} 832 Q{a+44} {y-22} 658 {y-10} Q{b-44} {y-22} {b} 832Z',LIP)
    if n=='A':   d=f'M580 832 Q658 818 736 832 Q730 {g(905)} 658 {g(908)} Q586 {g(905)} 580 832Z'; return buka(d)+top(584,732,818)+P(d,stroke=LINE,w=9)
    if n=='I/E': d=f'M554 830 Q658 824 762 830 Q734 {g(876)} 658 {g(878)} Q582 {g(876)} 554 830Z'; return buka(d,tongue=False)+top(578,738,822)
    if n=='O':   d=f'M620 836 Q624 808 658 808 Q692 808 696 836 Q694 {g(890)} 658 {g(892)} Q622 {g(890)} 620 836Z'; return P(d,LIP,LIP,30)+buka(d,teeth=False)
    if n=='U':   d=f'M634 836 Q636 820 658 820 Q680 820 682 836 Q680 {g(866)} 658 {g(868)} Q636 {g(866)} 634 836Z'; return P(d,LIP,LIP,34)+buka(d,False,False)
    if n=='F/V': return buka('M568 830 Q658 822 748 830 Q720 866 658 868 Q596 866 568 830Z',tongue=False)+P('M590 854 Q658 876 726 854 Q700 884 658 884 Q616 884 590 854Z',LIP,LINE,7)
    if n=='kaget': d='M612 848 Q612 806 658 806 Q704 806 704 848 Q704 916 658 918 Q612 916 612 848Z'; return buka(d,cid='mk')
    if n=='ngakak': d='M548 820 Q658 836 768 820 Q752 928 658 932 Q564 928 548 820Z'; return buka(d,cid='mn')
    raise KeyError(n)
blush=''.join(f'<ellipse cx="{x}" cy="710" rx="52" ry="24" fill="#E8735C" opacity=".32"/>' for x in (432,884))
def tear(x,y): return P(f'M{x} {y} Q{x+26} {y+40} {x} {y+56} Q{x-26} {y+40} {x} {y}Z','#9FD4F5',LINE,6)
EKS={ # nama: (mata, alis, mulut, tambahan)
 'netral':(eyes(),brows(),'tutup',''),
 'senyum':(eyes(open_=.8),brows(-8,-8),'senyum',blush),
 'ngakak':(eyes(mode='happy'),brows(-22,-22,-5,5),'ngakak',blush),
 'bingung':(eye(0,.95,look=(10,-6))+eye(1,.6,look=(10,-6)),brows(10,-34,8,-10),'datar',''),
 'panik':(eyes(open_=1.45,iris=.6),brows(-28,-28,-16,16),'kaget',tear(928,430)),
 'pasrah':(eyes(open_=.45,look=(0,8)),brows(2,2,-12,12),'datar',''),
 'ngantuk':(eye(0,mode='shut')+eye(1,.35,look=(0,8)),brows(14,8),'O',''),
 'haru':(eyes(open_=1.15,iris=1.2),brows(-10,-10,-15,15),'tutup',tear(440,628)+tear(876,628)),
}
def svg(e,b,m,x=''): return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{BASE}{b}{e}{mulut(m)}{x}</svg>'
if __name__=='__main__':
    os.makedirs('vektor/kepala',exist_ok=True); os.makedirs('vektor/ekspresi',exist_ok=True); os.makedirs('vektor/mulut',exist_ok=True)
    open('vektor/kepala/bgz_kepala_dasar_v2.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}">{BASE}</svg>')
    for n,(e,b,m,x) in EKS.items(): open(f'vektor/ekspresi/bgz_ekspresi_{n}_v2.svg','w').write(svg(e,b,m,x))
    for n in ['tutup','A','I/E','O','U','F/V','senyum','kaget']:
        nm=n.replace('/','-'); open(f'vektor/mulut/bgz_mulut_{nm}_v2.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="300" height="190" viewBox="508 770 300 190">{mulut(n)}</svg>')
