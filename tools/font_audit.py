"""Measure every script and message with the actual disc's packed advance table."""
import argparse,json
from collections import Counter
from build import OUTPUT,VERSION,translations
from records import GROUPS,DELTA,split
from training import visible,FIRST
from spacing import read_disc,decode
from disc import ROOT,files,dat,u,unpack
from vwf import BASE,pixels,dialogue_width,hooks
from boards import titles,extent

# Last three use conservative boxes from the project's character limits.
LIMITS={'dialogue':(22,480),'field':(18,432),'training':(18,432),
        'missions':(18,190),'equipment':(18,322),'biographies':(18,503),
        'history':(18,461),'help':(22,25*11),'recruitment':(22,32*11),
        'narration':(22,40*11)}
def audit():
    rows=translations()
    table,fonts=read_disc(OUTPUT)
    assert table==hooks()[BASE]
    metrics={}
    for member in fonts:
        small=member==1166
        for code in range(32,127):
            ch=chr(code)
            index=code-32 if code>32 else 159
            step=(table[index]>>(0 if small else 4))&15
            assert step==(pixels if small else dialogue_width)(ch)
            if code!=32:
                plane=decode(fonts[member],index,small)
                assert plane.any() and not plane[:,step-1:].any(),(member,ch)
            metrics[(18 if small else 22,ch)]=step
    # Use re-extracted lines including tokens, not just the editor copies.
    scripts={}
    with OUTPUT.open('rb') as f:
        for i in GROUPS:
            f.seek(files['BUILD.TOC'][0]+16+20*i)
            h=f.read(20)
            f.seek(dat+2048*u(h))
            for row in split(i,unpack(f.read(u(h,4)))):
                if row and row['status']!='empty':scripts[row['id']]=row['jp']
        f.seek(files['SLPM_658.13'][0])
        game=f.read(files['SLPM_658.13'][1])
        for key in rows:
            if key.startswith('M'):
                start=u(game,int(key[1:],16)-DELTA)-DELTA
                scripts[key]=game[start:game.index(0,start)].decode('ascii')
    assert set(scripts)=={k for k in rows if k[0] in 'DM'}
    result={}
    for k,text in scripts.items():
        if text!=rows[k]['en']:raise ValueError(k)
        category=GROUPS[int(k[1:5])] if k[0]=='D' else 'training' if int(k[1:],16)>=FIRST else 'field'
        size,limit=LIMITS[category]
        if category=='dialogue':
            assert text.startswith('%p') and text[2:5].isdigit() and text.count('\n')<=1
            text=text[5:]
        if category=='biographies':text=text.removesuffix('\\0')
        stats=result.setdefault(category,dict(records=0,lines=0,max_px=0,budget_px=limit))
        stats['records']+=1
        for line in visible(text).splitlines():
            if not line:continue
            width=sum(metrics[size,ch] for ch in line)
            if width>limit:raise ValueError((k,width,limit))
            stats['lines']+=1
            if width>stats['max_px']:stats.update(max_px=width,widest=k)
    board=[(extent(rows[t['id']]['en']),t['id']) for t in titles()]
    assert max(board)[0]<=160
    return dict(build=VERSION,records=len(rows),types=dict(Counter(k[0] for k in rows)),
                lines=sum(s['lines'] for s in result.values()),groups=result,
                rotated_titles=len(board),max_strip_px=max(board)[0])
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write',action='store_true')
    args=p.parse_args()
    data=json.dumps(audit(),indent=2)+'\n'
    print(data)
    if args.write:(ROOT/'docs/font_metrics.json').write_text(data,'utf8')

