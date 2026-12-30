"""Floor legends on the two-level briefing maps. Coordinates in the 256px plane."""
import sys
import numpy as np
from disc import entry,unpack
from tim2 import pictures
from records import save,EN,fingerprint
from labels import stamp
BOXES={1647:((114,23),(172,24)),1648:((111,23),(174,24)),1649:((94,23),(205,24)),
       1650:((117,28),(212,46)),1651:((117,28),(212,46)),1652:((117,28),(212,46)),
       1653:((101,51),(194,52)),1654:((113,73),(214,74))}

def compile_map(i,raw,labels,palette):
    buf=np.frombuffer(raw,'u1').reshape(256,256).copy()
    # Select by visible intensity in this map's CSM1 palette, not index.
    def brightness(k):
        p=4*((k&~24)|((k&8)<<1)|((k&16)>>1))
        r,g,b,a=palette[p:p+4]
        return a*(r+g+b)//384
    ink=[min(range(256),key=lambda k:abs(brightness(k)-y)) for y in (23,50,77,105,130,180)]
    for (x,y),s in zip(BOXES[i],labels.split('|'),strict=True):
        if s not in ('1F','2F'):raise ValueError(s)
        # In the eighth variant the corridor extends under the first digit.
        left=x+2 if i==1654 and s=='1F' else x
        buf[y:y+18,left:x+32]=0
        stamp(buf,(left,y,30,18),s,'compact',18,ink)
    return buf.tobytes()

def prepare(write):
    from archive import repack
    rows=[]
    for i in BOXES:
        d=unpack(entry(i))
        (_,w,h,t,o,n,p,c),=pictures(d)
        if (w,h,t,p,c)!=(256,256,5,1024,3):raise ValueError(i)
        raw=d[o:o+n]
        key=f'T{i}.000'
        en='1F|2F'
        r=compile_map(i,raw,en,d[o+n:o+n+p])
        packed=repack(i,d[:o]+r+d[o+n:])
        print(key,BOXES[i],en,len(packed))
        rows.append(dict(id=key,jp='1階|2階',en=en,status='reviewed',offset=o,w=w,h=h,sig=fingerprint(raw)))
    if write:save(EN/'floors.json',rows)
if __name__=='__main__':prepare('--write' in sys.argv)
