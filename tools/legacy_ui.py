"""Earlier HUD and mission variants, including aligned TIM2 image tails."""
import sys
import numpy as np
from disc import entry,unpack,hdr
from tim2 import pictures
from records import EN,fingerprint,save
from archive import repack
from labels import stamp

STYLES='Ten|Hok|Ono|Shi|Jig|Oth|Hoz|Yag|Gun|I|II'
TEXT={(1065,1):'Family|Given',(1065,7):'I',(1065,8):'II',
      (1071,4):STYLES,(1072,0):STYLES,(1071,10):'Foul x',(1071,13):'Reload!',
      (1078,4):'Paused',(1082,25):'Low Fame'}
for i in [1080,1081,1082]:
    TEXT[i,5]='Move|OK|Back'
    TEXT[i,7]='Mission'
    TEXT[i,11]='Missions'
    TEXT[i,15 if i==1081 else 14]='Choose a mission.'

def render(i,j,raw,w,h,t,s,palette):
    if s!=TEXT[i,j] or t!=4:raise ValueError((i,j,s))
    n=w*h//2
    if not 0<=len(raw)-n<128:raise ValueError((i,j,n,len(raw)))
    r=np.frombuffer(raw[:n],'u1')
    a=np.stack([r&15,r>>4],axis=-1).reshape(h,w)
    parts=s.split('|')
    if i==1065:
        a.fill(0)
        if j==1:
            for k,word in enumerate(parts):stamp(a,(k*80,0,80,23),word,'compact',18,[7,5,3,2,1],9)
        else:stamp(a,(0,0,w,h),s,'heading',21,[9,10,11,13,14],7)
    elif (i,j) in ((1071,4),(1072,0)):
        a.fill(0)
        for k,word in enumerate(parts):
            stamp(a,(32*(k%4),32*(k//4),32,32),word,'compact',17,[9,6,4,2,1],11)
    elif i==1071:
        a.fill(0)
        if j==10:stamp(a,(0,0,w,h),s,'compact',17,[13,9,6,4,1],9)
        else:stamp(a,(0,0,w,h),s,'compact',15,[7,5,3,2,1],9)
    elif i==1078:
        a[7:33,10:118]=0
        stamp(a,(10,7,108,26),s,'heading',21,[7,5,4,2,1])
    elif j==5:
        for word,(x,width) in zip(parts,[(16,42),(74,42),(133,35)],strict=True):
            a[:,x:x+width]=0
            stamp(a,(x,0,width,16),word,'compact',13,[6,8,10,12,15],2)
    elif j==25:
        a.fill(0)
        stamp(a,(0,0,w,h),s,'heading',19,[14,10,7,3,1])
    else:
        a.fill(0)
        stamp(a,(0,0,w,h),s,'heading' if j in (7,11) else 'compact',20,[7,9,11,13,15],6)
    return (a[:,::2]|(a[:,1::2]<<4)).tobytes()+raw[n:]

def prepare(write):
    rows=[]
    for i in sorted({i for i,j in TEXT}):
        d=bytearray(unpack(entry(i)))
        for j,(_,w,h,t,o,n,pal,c) in enumerate(pictures(bytes(d))):
            if (i,j) not in TEXT:continue
            s=TEXT[i,j]
            raw=bytes(d[o:o+n])
            new=render(i,j,raw,w,h,t,s,d[o+n:o+n+pal])
            if len(new)!=n or raw==new:raise ValueError((i,j))
            d[o:o+n]=new
            rows.append(dict(id=f'T{i}.{j:03}',sig=fingerprint(raw),w=w,h=h,offset=o,en=s,status='reviewed'))
        print(i,len(repack(i,bytes(d))),'of',hdr(i)[2]*2048,rows[-1]['en'])
    print(len(rows),'alternate labels')
    if write:save(EN/'legacy_ui.json',rows)
if __name__=='__main__':prepare('--write' in sys.argv)
