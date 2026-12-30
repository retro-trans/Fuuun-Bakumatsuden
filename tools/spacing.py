"""Compare the widths of decoded PS2 glyphs with native PCSX2 captures."""
import argparse, html
from pathlib import Path
import numpy as np
from PIL import Image
from build import OUTPUT, VERSION, translations
from noto import face
from disc import ROOT,files,dat,u,unpack
from records import DELTA
from vwf import BASE

UI=ROOT/'work/ui'
# Label, capture, string, line, member, left/top/width/height, brightness range.
CASES=[
 ('Dialogue','line_21','D1319.004',0,1167,(58,400,500,25),65,255),
 ('Second line','line_21','D1319.004',1,1167,(58,425,500,25),65,255),
 ('Speaker','line_21','E33100A',0,1167,(35,370,500,29),65,255),
 ('Centered prompt','card','E396080',0,1166,(75,163,490,17),0,116),
 ('Long prompt','card','E396080',2,1166,(75,204,490,20),0,116),
 ('Battle message','battle','M33EDD0',1,1166,(164,432,300,23),110,255),
 ('Mission','objective','D1436.000',0,1166,(286,128,200,19),110,255),
]

def read_disc(path):
    with path.open('rb') as f:
        f.seek(files['SLPM_658.13'][0]+BASE-DELTA)
        table=f.read(160)
        fonts={}
        for i in (1166,1167):
            f.seek(files['BUILD.TOC'][0]+16+20*i)
            info=f.read(20)
            f.seek(dat+u(info)*2048)
            fonts[i]=unpack(f.read(u(info,4)))
    return table,fonts

def decode(raw,index,small):
    size,pitch=(18,7) if small else (22,6)
    pos=u(raw,4)+24+size*pitch*index
    plane=np.zeros((size,size),dtype=int)
    for y in range(size):
        row=raw[pos+y*pitch:pos+(y+1)*pitch]
        for x in range(size):
            off,bit=divmod(x*(3 if small else 2),8)
            v=row[off]>>bit
            if small and bit==6:v=v*2+(row[off+1]&1)
            if small and bit==7:v=v*4+(row[off+1]&3)
            plane[y,x]=v & (7 if small else 3)
    # Strip the three shadow levels when comparing visible ink.
    return np.maximum(0,plane-4) if small else plane

def simulate(table,fonts,member,line):
    small=member==1166
    ids=[159 if c==' ' else ord(c)-32 for c in line]
    steps=[(table[n]>>(0 if small else 4))&15 for n in ids]
    sim=np.zeros((18 if small else 22,sum(steps)),dtype=int)
    x=0
    for index,step in zip(ids,steps):
        if index!=159:
            cell=decode(fonts[member],index,small)
            assert not cell[:,step:].any(),(line,index)
            sim[:,x:x+step]=cell[:,:step]
        x+=step
    return sim

def measure(path,box,lo,hi):
    x,y,w,h=box
    with Image.open(path) as im:
        gray=np.asarray(im.convert('L'))[y:y+h,x:x+w]
    return ((gray>=lo)&(gray<=hi)).sum(axis=0)

def extent(counts):
    left,*_,right=np.flatnonzero(counts>1)
    return int(left),int(right-left+1)

def compare(folder):
    table,fonts=read_disc(OUTPUT)
    rows=translations()
    for label,frame,key,i,member,box,lo,hi in CASES:
        line=rows[key]['en'].removeprefix('%p000').splitlines()[i]
        sim=simulate(table,fonts,member,line)
        old=measure(UI/f'noto52-{frame}.png',box,lo,hi)
        actual=measure(folder/(frame+'.png'),box,lo,hi)
        predicted=(sim>=2).sum(axis=0)
        start,span=extent(predicted)
        left,seen=extent(actual)
        before=extent(old)[1]
        offset=left-start
        # Compare the whole column profile, including internal word spaces.
        scores=[]
        for dx in range(offset-2,offset+3):
            if dx<0 or dx+sim.shape[1]>len(actual):continue
            ref=actual[dx:dx+sim.shape[1]]
            scores.append((float(np.corrcoef(ref,predicted)[0,1]),dx))
        score,origin=max(scores,default=(0,offset))
        print(label, 'advance',sim.shape[1],'ink',before,span,seen,'r',round(score,3),'x',box[0]+origin)
        font=face('menu',16) if member==1166 else face('dialogue',19)
        yield label,frame,key,box,sim,origin,before,span,seen,score,round(font.getlength(line))

def preview(sim,origin,w,dark):
    # SVG runs in PS2 pixel units, so the preview needs no browser font metrics.
    ink='#19191a' if dark else '#ddd'
    h=sim.shape[0]
    svg=f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" shape-rendering="crispEdges">'
    for value in (1,2,3):
        path=[]
        for y,row in enumerate(sim):
            edges=np.flatnonzero(np.diff(np.r_[False,row==value,False]))
            for a,b in edges.reshape(-1,2):
                path.append(f'M{origin+a} {y}h{b-a}v1H{origin+a}z')
        svg+=f'<path fill="{ink}" opacity="{value/3:.2f}" d="{"".join(path)}"/>'
    return svg+'</svg>'

def report(results):
    doc="""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Noto Sans spacing · Fuuun Bakumatsuden 0.1.53</title>
<link rel="stylesheet" href="../../tools/fonts/gallery.css">
<style>
body{background:#17191c;color:#f6f3eb;max-width:890px;margin:2rem auto;padding:0 4vw 4rem;line-height:1.55}
a{color:#e9c787;text-underline-offset:.25em}
h1{font-size:clamp(1.6rem,4vw,2.5rem);margin:.6em 0 .3em;line-height:1.15}
p{color:#c7cbd3;margin:.6em 0 1.2em}
section{border-top:1px solid #40454c;padding:1rem 0 1.5rem}
h2{font-size:1.18rem;margin:.3em 0 .7em}
.strip{overflow:auto}
.row{display:grid;grid-template-columns:135px 510px 80px;align-items:center;min-width:725px;margin:.3em 0;font-size:.92rem}
b{font-weight:600;text-align:right;font-variant-numeric:tabular-nums}
.slot{height:38px;display:flex;align-items:center;background:#090a0b}
.light{background:#d6d1c2}
.sim{color:#e9c787}
.slot a{display:block;background-repeat:no-repeat}
.slot a:focus-visible,.slot a:hover{outline:2px solid #e9c787}
</style>
<a href="../playtests/Fuuun-20261230-014942/index.html">Playtest gallery</a> · <a href="noto52.html">Earlier font comparison</a>
<h1>Noto Sans spacing · 0.1.53</h1>
<p>Each group shows the old spacing, a simulation from the new PS2 font data and the same line in PCSX2. Select a game sample for the full 640 × 480 frame.</p>
<p>Widths measure the visible ink from the first to the last column with at least two foreground pixels. The simulation aligns horizontally with the capture and omits shadows and video filtering. Advance includes the space up to the next character. The PS2 limits wide letters to fit the original cells and preserves a minimum gap for narrow letters.</p>
"""
    for label,frame,key,box,sim,origin,before,span,seen,score,natural in results:
        x,y,w,h=box
        doc+=f'<section><h2>{html.escape(label)}</h2><div class="strip">'
        for tag,title,width in [('52','Game · 0.1.52',before),('sim','Simulation',span),('53','Game · 0.1.53',seen)]:
            if tag=='sim':
                body=preview(sim,origin,w,frame=='card')
            else:
                img=f'noto{tag}-{frame}.png'
                body=f'<a aria-label="Open {label} in {title}" href="{img}" style="width:{w}px;height:{h}px;background-image:url({img});background-position:-{x}px -{y}px"></a>'
            color=' light' if frame=='card' else ''
            doc+=f'<div class="row {tag}"><span>{title}</span><div class="slot{color}">{body}</div><b>{width} px</b></div>\n'
        doc+=f'</div><p>Natural Noto Sans advance {natural} px · PS2 advance {sim.shape[1]} px</p>'
        if frame=='objective':
            doc+='<p>The tip of the final r is faint. At a brightness threshold of 100 instead of 110, the game sample measures 102 px. The letter is intact.</p>'
        doc+='</section>\n'
    return doc+'</html>\n'

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path,help='Fresh replay directory')
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    results=list(compare(args.folder))
    if args.write and VERSION!='0.1.53':parser.error('The 0.1.53 archive is read only on later builds.')
    if args.write:
        for _,frame,_,_,_,_,_,span,seen,score,natural in results:
            if abs(span-seen)>3 or not score>=.95:
                raise ValueError(f'Check {frame} against the capture')
            if (UI/f'noto53-{frame}.png').read_bytes()!=(args.folder/(frame+'.png')).read_bytes():
                raise ValueError(f'Archive {frame} before publishing the comparison')
        (UI/'spacing53.html').write_text(report(results),encoding='utf8')

