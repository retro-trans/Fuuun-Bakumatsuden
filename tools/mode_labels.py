"""Button legends, headings and exact copies in alternate modes."""
import sys
from disc import entry,unpack
from records import EN,save,load,fingerprint
from tim2 import pictures

SHARED={}
for member,src,pairs in [
        (978,963,{5:10,14:19,29:58,34:63,45:73}),
        (986,963,{5:5,40:70,41:71,42:72}),
        (991,964,{15:108}),(994,964,{18:108,21:101}),
        (995,964,{16:108,24:123,25:125,26:120,28:101}),
        (1000,971,{2:2,3:3,5:5,7:7,35:2,38:7,46:5,53:29}),
        (1001,971,{2:2,3:3,5:5,7:7,17:2,18:3,20:5,22:7,29:2,30:3,32:5,34:7,
                   39:2,47:2,52:2,63:29})]:
    for j,k in pairs.items():SHARED[member,j]=(src,k)

UNIQUE={(994,17):'Versus',(995,17):'Solo Trial',(995,18):'Missions',
        (995,19):'Co-op Trial',(995,20):'Character',(995,23):'Choose a fighter for this mission.'}
BUTTONS={}
for i,a,b in [(994,19,20),(995,22,27)]:
    UNIQUE[i,a]='Faction|OK|Back'
    UNIQUE[i,b]='OK|Remove'
    BUTTONS[i,a]=[(47,134),(162,193),(222,252)]
    BUTTONS[i,b]=[(22,52),(81,168)]

def records():
    from labels import compile_label
    labels={r['id']:r['en'] for f in EN.glob('*.en.json') for r in load(f)}
    cache={}
    def plane(i,j):
        if i not in cache:
            d=unpack(entry(i))
            cache[i]=(d,list(pictures(d)))
        d,desc=cache[i]
        _,w,h,t,o,n,p,c=desc[j]
        return w,h,t,c,d[o:o+n],d[o+n:o+n+p]
    for i,j in sorted(SHARED.keys()|UNIQUE.keys()):
        data=plane(i,j)
        w,h,t,c,raw,palette=data
        k=f'T{i}.{j:03}'
        if (i,j) in SHARED:
            a,b=SHARED[i,j]
            if plane(a,b)!=data:raise ValueError(k)
            en=labels[f'T{a}.{b:03}']
        else:en=UNIQUE[i,j]
        new=compile_label(raw,w,h,t,k,en)
        if len(new)!=len(raw) or new==raw:raise ValueError(k)
        yield dict(id=k,en=en,status='reviewed',sig=fingerprint(raw),w=w,h=h,offset=cache[i][1][j][4])

if __name__=='__main__':
    rows=list(records())
    print(len(rows),'pictures,',len(SHARED),'duplicates')
    for r in rows:print(r['id'],r['en'])
    if '--write' in sys.argv:save(EN/'mode_labels.json',rows)
