import cv2, numpy as np, random, subprocess, os
ROOT=os.environ.get('BGZ_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
random.seed(7)
g=cv2.cvtColor(cv2.imread(os.path.join(ROOT,'acuan','kepala_acuan_e31c1552.png')),cv2.COLOR_BGR2GRAY)
def traced(seed,k,eps=1.6):
    m=(g<72).astype(np.uint8)*255
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k)))
    n,l,st,ce=cv2.connectedComponentsWithStats(m)
    x,y=seed
    ys,xs=np.nonzero(l); i=np.argmin((xs-x)**2+(ys-y)**2); c=l[ys[i],xs[i]]
    cs,_=cv2.findContours((l==c).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    p=cv2.approxPolyDP(max(cs,key=cv2.contourArea),eps,True)[:,0].astype(float)
    # smooth polygon
    q=[]
    for i in range(len(p)):
        a,b=p[i],p[(i+1)%len(p)]; q+=[a*.8+b*.2,a*.2+b*.8]
    return 'M'+' L'.join(f'{a:.1f} {b:.1f}' for a,b in q)+'Z'
keep=g.copy(); g[660:,:330]=255; g[545:,985:]=255; g[640:,940:]=np.where(np.arange(g.shape[1]-940)>45,255,g[640:,940:])
hair=traced((540,70),7); g=keep
browL=traced((330,480),7,1.2); browR=traced((660,400),7,1.2)
SK,SH,LINE,HR,LIP='#F9B885','#D68E5F','#17110F','#171210','#F19C74'
def P(d,fill='none',stroke='none',w=0,extra=''):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'
def G(i,c): return f'<g id="{i}">{c}</g>'
face='M215 330 C170 470 188 780 226 930 C255 1005 335 1068 440 1108 C520 1140 640 1128 730 1074 C850 1005 955 925 985 815 C1002 720 995 560 945 460 C900 320 830 225 700 208 C560 190 440 225 350 285 C270 325 230 320 215 330Z'
neck='M250 960 C300 1045 335 1100 350 1265 L1015 1205 C1003 1060 1000 930 990 790 L700 960Z'
earL='M205 705 C170 672 133 700 132 760 C132 835 165 915 222 935 L240 800Z'
earR='M975 590 C1000 525 1085 520 1112 600 C1140 690 1105 790 1045 815 C1015 828 985 815 975 790Z'
def stubble(pts,n,ln,ang,wd,op,jit=8):
    pts=np.array(pts,float); seg=np.diff(pts,axis=0); L=np.hypot(*seg.T); cum=np.r_[0,np.cumsum(L)]; o=''
    for _ in range(n):
        s=random.uniform(0,cum[-1]); i=min(np.searchsorted(cum,s,'right')-1,len(seg)-1)
        x,y=pts[i]+seg[i]*((s-cum[i])/L[i]); x+=random.gauss(0,jit*.6); y+=random.gauss(0,jit)
        a=np.radians(ang(x)+random.uniform(-14,14)); l=ln*random.uniform(.5,1.2)
        o+=P(f'M{x:.1f} {y:.1f} l{np.cos(a)*l:.1f} {np.sin(a)*l:.1f}',stroke='#3A2418',w=wd,extra=f'opacity="{op*random.uniform(.6,1):.2f}"')
    return o
# ears
ears=(P(earL,SK,LINE,10)+P('M160 735 C185 722 200 752 205 790 C210 830 195 850 205 880',stroke=LINE,w=5)+P('M162 755 C185 760 195 800 188 840 C172 815 158 790 162 755Z',SH,extra='opacity=".55"')
     +P(earR,SK,LINE,10)+P('M1005 650 C1010 590 1060 560 1085 600 C1110 640 1095 715 1060 745',stroke=LINE,w=5)+P('M1005 660 C1040 650 1062 690 1045 725 C1035 745 1015 735 1003 745 C1022 720 1022 690 1005 660Z',SH,LINE,4))
neckL=P(neck,SK)+P('M255 970 C320 1070 500 1150 640 1140 C780 1120 910 1010 988 900 L1000 1010 C900 1110 760 1185 620 1200 L355 1195 C340 1110 300 1045 255 970Z',SH,extra='opacity=".62"')+P('M228 940 C280 1025 335 1090 348 1180',stroke=LINE,w=10)+P('M990 800 C992 920 1002 1010 1008 1070',stroke=LINE,w=10)
shirt=P('M160 1200 C220 1150 290 1120 345 1095 C380 1175 500 1225 660 1220 C830 1205 950 1135 1010 1050 C1090 1075 1170 1110 1240 1160 L1260 1320 L140 1320Z','#322A28',LINE,9)+P('M340 1110 C385 1200 520 1248 670 1240 C840 1225 965 1150 1020 1062',stroke='#17110F',w=6)
faceL=P(face,SK)+P('M232 935 C262 1005 340 1068 440 1108 C520 1138 640 1128 730 1074 C850 1005 955 925 985 815',stroke=SH,w=5,extra='opacity=".8"')
faceL+=P('M205 440 C215 370 290 320 400 250 C360 300 345 350 320 395 C290 420 240 435 205 440Z',SH,extra='opacity=".45"')
faceL+=P('M420 1070 C470 1095 500 1112 545 1110 C600 1115 670 1098 725 1055',stroke=LINE,w=7,extra='opacity=".85"')
beard=(stubble([(300,1040),(400,1075),(480,1095),(600,1095),(700,1065),(750,1025)],230,27,lambda x:80+(x-550)*-.08,2.0,.62,9)
      +stubble([(740,1030),(850,985),(940,915),(968,820),(970,700),(960,640)],270,16,lambda x:52,1.8,.5,8)
      +stubble([(520,1060),(580,1050),(640,1060)],40,30,lambda x:80,2.2,.55,8))
must=(stubble([(408,878),(440,845),(490,812),(525,802)],130,20,lambda x:135,2.1,.75,4)+stubble([(535,796),(590,792),(640,806),(702,832)],130,20,lambda x:48,2.1,.75,4))
nose=(P('M440 690 C420 715 432 750 465 746',stroke=LINE,w=5)+P('M582 652 C618 662 626 700 600 722',stroke=LINE,w=4)
     +P('M455 728 C470 714 486 722 494 730 C480 740 464 740 455 728Z',LINE)+P('M541 712 C552 698 576 698 588 710 C574 718 556 718 541 712Z',LINE)
     +P('M465 746 C490 752 520 735 545 725 C565 725 590 725 600 718 C575 745 545 735 520 748 C500 758 478 755 465 746Z',SH,extra='opacity=".55"')
     +P('M457 518 C480 555 482 590 472 628 C466 648 456 662 450 674',stroke='#9A5B38',w=4,extra='opacity=".75"'))
mouth=(P('M425 882 C460 850 488 822 525 818 C548 815 558 826 575 818 C610 806 660 812 692 828 C650 838 620 836 590 838 C540 852 480 862 425 882Z','#D9855F')
      +P('M427 884 C480 862 540 852 590 838 C625 836 660 840 690 830 C660 858 620 900 540 906 C490 908 455 896 427 884Z',LIP,extra='opacity=".8"')
      +P('M424 884 C445 888 456 872 478 866 C512 858 540 854 568 842 C600 830 640 844 672 834 C684 830 690 828 694 826',stroke=LINE,w=8)
      +P('M505 920 C535 912 570 914 605 904 C580 926 535 934 505 920Z',SH,extra='opacity=".8"'))
def eye(white,lid,low,cx,cy,crease,i):
    return (f'<clipPath id="c{i}"><path d="{white}"/></clipPath>'+P(white,'#FBF4EE')
      +G('iris'+i,f'<g clip-path="url(#c{i})"><ellipse cx="{cx}" cy="{cy}" rx="34" ry="35" fill="#2A170F"/><circle cx="{cx}" cy="{cy}" r="17" fill="#0C0604"/><ellipse cx="{cx-10}" cy="{cy-11}" rx="9" ry="7" fill="#fff"/></g>')
      +G('lid'+i,P(lid,stroke=LINE,w=11))+P(low,stroke='#7A4630',w=3)+P(crease,stroke='#A9653F',w=4,extra='opacity=".7"'))
eyes=(eye('M300 624 C330 600 370 584 400 588 C415 590 428 596 434 600 C415 622 385 636 350 640 C325 640 308 634 300 624Z','M290 628 C325 598 385 572 436 598','M312 640 C345 650 385 640 418 614',375,608,'M310 660 C345 675 385 660 405 636','L')
     +eye('M612 556 C640 530 675 520 710 522 C735 524 750 530 762 534 C745 555 710 568 670 570 C640 570 620 565 612 556Z','M608 558 C645 522 710 510 770 532','M625 571 C660 578 710 570 745 552',688,543,'M625 590 C655 610 700 605 730 585','R'))
brows=G('browL',P(browL,HR)+''.join(P(f'M{418+i*7} {452+i} q14 12 14 32',stroke=HR,w=3) for i in range(3)))+G('browR',P(browR,HR)+''.join(P(f'M{545+i*7} {418-i*2} q-2 20 12 34',stroke=HR,w=3) for i in range(3)))
strands=''.join(P(d,stroke='#4A3B34',w=w,extra='opacity=".75"') for d,w in [
 ('M330 110 C420 55 560 45 690 75',7),('M390 190 C450 130 550 115 660 135',6),('M430 205 C500 160 590 155 690 190',5),('M230 210 C290 140 370 100 470 85',6),
 ('M110 390 C150 320 230 280 290 210',7),('M90 440 C130 380 200 340 270 300',5),('M130 520 C140 440 200 380 240 350',5),('M620 90 C720 100 800 140 850 190',6),
 ('M880 260 C950 300 1000 350 1030 430',7),('M860 310 C930 370 960 430 980 520',5),('M300 330 C320 270 370 220 440 190',5),('M720 150 C780 160 830 190 860 220',4)])
hairL=P('M174 540 L195 540 C202 620 214 705 214 775 C194 735 178 680 174 540Z',HR)+P(hair,HR,LINE,4)+strands+P('M240 100 C255 98 270 92 285 95 M862 92 C885 120 893 150 897 185 M900 195 C915 185 935 188 950 188 M955 212 C985 220 1000 232 1010 245',stroke=HR,w=5)
sil=[hair,face,neck,earL,earR]; SHIRT='M160 1200 C220 1150 290 1120 345 1095 C500 1060 850 1040 1010 1050 C1090 1075 1170 1110 1240 1160 L1260 1320 L140 1320Z'
sticker=''.join(P(d,'#fff','#fff',80) for d in sil)
def body(rot): return (G('leher',neckL)+f'<g id="baju" transform="rotate({-rot} 640 1220)">{shirt}</g>'+G('telinga',ears)+G('wajah',faceL)+G('jenggot',beard)+G('mata',eyes)+G('hidung',nose)+G('mulut',mouth)+G('kumis',must)+G('alis',brows)+G('rambut',hairL))
def svg(rot):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="1400" height="1500" viewBox="-110 -110 1400 1500"><rect x="-110" y="-110" width="1400" height="1500" fill="#FCF7EF"/>'
            f'<g transform="rotate({rot} 590 700)">{G("stiker",sticker+f'<path d="{SHIRT}" fill="#fff" stroke="#fff" stroke-width="60" stroke-linejoin="round" transform="rotate({-rot} 640 1220)"/>')}{body(rot)}</g></svg>')
