"""8 ekspresi dan 8 bentuk mulut."""
from head import *
INK=LINE
EY,BR,MO=eyes,brows,mouth
def peye(cx,cy,top,bot,iris=1.0,look=(0,0),closed=None,i='a'):
    t=f'translate({cx} {cy}) rotate(-11)'
    if closed=='happy': return f'<g transform="{t}">'+P('M-66 10 Q0 -38 66 8',stroke=INK,w=13)+'</g>'
    if closed=='shut': return f'<g transform="{t}">'+P('M-66 0 Q0 24 66 -2',stroke=INK,w=12)+'</g>'
    w=f'M-68 6 Q0 {-top} 68 0 Q10 {bot} -68 6Z'
    return (f'<g transform="{t}"><clipPath id="e{i}"><path d="{w}"/></clipPath>'+P(w,'#FBF4EE')
      +f'<g clip-path="url(#e{i})"><circle cx="{look[0]}" cy="{look[1]}" r="{32*iris}" fill="#2A170F"/><circle cx="{look[0]}" cy="{look[1]}" r="{16*iris}" fill="#0C0604"/><circle cx="{look[0]-10*iris}" cy="{look[1]-11*iris}" r="{8*iris}" fill="#fff"/></g>'
      +P(f'M-76 10 Q0 {-top-6} 76 0',stroke=INK,w=11)+P(f'M-58 14 Q8 {bot+4} 62 6',stroke='#7A4630',w=3)+'</g>')
def pair(top,bot,**k): return peye(368,612,top,bot,i='L',**k)+peye(687,542,top,bot,i='R',**k)
def brow(al=0,ar=0,dl=0,dr=0):
    o=''
    for d,a,dy,cx,cy in [(browL,al,dl,340,480),(browR,ar,dr,660,415)]:
        o+=f'<g transform="translate({dy*.19} {dy}) rotate({a} {cx} {cy})">{P(d,HR)}</g>'
    return o
def M(c): return f'<g transform="translate(562 862) rotate(-11)">{c}</g>'
def opening(d,teeth=None,tongue=None):
    o=P(d,'#4A1712')
    o+=f'<clipPath id="mc"><path d="{d}"/></clipPath><g clip-path="url(#mc)">'
    if teeth: o+=P(teeth,'#FFF9F2')
    if tongue: o+=P(tongue,'#D96A5F')
    return M(o+'</g>'+P(d,stroke=INK,w=8))
mouths={
 'tutup':M(P('M-100 0 C-50 6 40 6 100 -4',stroke=INK,w=9)+P('M-70 8 C-30 40 40 40 70 4C30 14 -30 16 -70 8Z',LIP,extra='opacity=".8"')),
 'A':opening('M-88 -6 C-40 -22 40 -22 88 -8 C70 80 -60 84 -88 -6Z','M-95 -30 H95 V6 H-95Z','M-60 70 C-30 30 30 30 60 68 L40 95 H-40Z'),
 'I/E':opening('M-108 -8 C-40 -20 40 -20 108 -12 C70 42 -70 44 -108 -8Z','M-115 -30 H115 V10 H-115Z'),
 'O':opening('M-46 8 C-46 -30 46 -30 46 8 C46 72 -46 72 -46 8Z',None,'M-40 60 C-20 34 20 34 40 60 V90 H-40Z'),
 'U':M(P('M-42 4 C-42 -26 42 -26 42 4 C42 40 -42 40 -42 4Z',LIP,INK,7)+P('M-20 6 C-20 -10 20 -10 20 6 C20 22 -20 22 -20 6Z','#4A1712')),
 'F/V':opening('M-84 -6 C-40 -16 40 -16 84 -8 C50 30 -50 32 -84 -6Z','M-90 -30 H90 V12 H-90Z')+M(P('M-58 14 C-20 4 20 4 58 12 C30 40 -30 40 -58 14Z',LIP,INK,5)),
 'senyum':M(P('M-104 -14 C-60 30 60 30 104 -20',stroke=INK,w=10)+P('M-62 22 C-20 46 30 44 60 18C20 34 -20 34 -62 22Z',LIP,extra='opacity=".85"')),
 'kaget':opening('M-40 24 C-40 -28 40 -28 40 24 C40 92 -40 92 -40 24Z'),
}
laugh=opening('M-112 -14 C-40 -22 40 -22 112 -20 C90 100 -80 104 -112 -14Z','M-120 -40 H120 V8 H-120Z','M-70 80 C-35 36 35 36 70 76 L50 110 H-50Z')
tear=lambda x,y:P(f'M{x} {y} C{x+26} {y+38} {x+18} {y+58} {x} {y+58} C{x-18} {y+58} {x-24} {y+36} {x} {y}Z','#BFE6FF','#3A7FB0',5)
blush=''.join(f'<ellipse cx="{x}" cy="{y}" rx="62" ry="28" fill="#F0806A" opacity=".38" transform="rotate(-11 {x} {y})"/>' for x,y in [(320,745),(790,660)])
expr={
 'netral':(EY,BR,MO),
 'senyum':(pair(44,34),brow(dl=-10,dr=-10),mouths['senyum']+blush),
 'ngakak':(pair(0,0,closed='happy'),brow(-4,4,-24,-24),laugh+blush),
 'bingung':(pair(46,30,look=(14,-6)),brow(8,-10,12,-38),M(P('M-70 14 C-30 -8 20 20 70 -8',stroke=INK,w=9))),
 'panik':(pair(78,58,iris=.62),brow(-16,16,-34,-34),mouths['A']+tear(880,330)),
 'pasrah':(pair(18,28,look=(0,10)),brow(-10,10,8,8),M(P('M-80 16 C-40 -10 40 -10 80 14',stroke=INK,w=9))),
 'ngantuk':(peye(368,612,0,0,closed='shut')+peye(687,542,8,26,look=(0,8),i='R'),brow(dl=16,dr=8),mouths['O']),
 'haru':(pair(58,44,iris=1.18),brow(-18,18,-8,-8),M(P('M-72 10 C-40 -6 -10 18 20 4 C40 -4 56 0 70 10',stroke=INK,w=9))+tear(300,650)+tear(770,575)),
}
