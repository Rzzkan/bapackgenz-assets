"""Properti galon + pose bawa galon, diturunkan dari pose bawa cucian v2 (lengan dan tangan digambar ulang di atas galon).
python3 src/galon.py"""
import re
F=2.3425                                   # koordinat pratinjau 800px -> viewBox pose
def galon(penuh):
    """Galon rebah, lebar 500 x tinggi 420 (koordinat 800px)."""
    badan='#5BB8F0' if penuh else '#D6F0FF'
    s=(f'<g stroke="#14100E" stroke-width="7" stroke-linejoin="round">'
       f'<rect x="134" y="425" width="488" height="400" rx="110" fill="{badan}"/>'
       '<path d="M620 560 h24 v-12 h30 v130 h-30 v-12 h-24Z" fill="#0B45C9"/>')
    for x in (235,330,425,520): s+=f'<path d="M{x} 432 q-26 193 0 386" fill="none" stroke="{"#2E86C8" if penuh else "#8CC9EC"}" stroke-width="9"/>'
    if not penuh: s+='<path d="M180 770 q200 40 365 0" fill="none" stroke="#8CC9EC" stroke-width="12"/>'
    return s+'<path d="M185 520 q10 -55 75 -68" fill="none" stroke="#fff" stroke-width="18" stroke-linecap="round"/></g>'
TANGAN=[[(100,565),(150,580),(158,625),(185,660),(215,703),(270,680),(292,682),(294,698),(272,712),(232,722),(322,736),(347,736),(340,752),(347,772),(335,782),(300,790),(250,793),(180,782),(120,737),(78,670),(80,618)],
        [(697,562),(645,578),(612,650),(577,702),(548,712),(520,688),(486,682),(480,696),(500,712),(520,735),(492,752),(452,736),(428,742),(446,754),(440,772),(466,786),(520,794),(600,772),(682,722),(722,670),(718,618)]]
s=open('vektor/pose/bgz_pose_cucian_v2.svg').read()
poli=''.join('<path d="M'+' L'.join(f'{x*F:.0f} {y*F:.0f}' for x,y in p)+'Z"/>' for p in TANGAN)
for nama,penuh in (('galon-kosong',False),('galon-penuh',True)):
    g=f'<g transform="scale({F})">{galon(penuh)}</g><clipPath id="tgn">{poli}</clipPath><g clip-path="url(#tgn)"><use href="#badan"/></g>'
    i=s.rindex('</svg>')
    open(f'vektor/pose/bgz_pose_{nama}_v2.svg','w').write(s[:i]+g+s[i:])
