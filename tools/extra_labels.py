"""Secondary mode graphics and duplicate event lettering on the retail disc."""
import numpy as np
from PIL import Image,ImageFilter
import sys
from disc import entry,unpack,hdr
from records import EN,save,fingerprint
from tim2 import pictures
from labels import stamp,compile_label
from archive import repack
from trials import rotate
import trials,event_art

TEXT={(963,92):'Special',(970,17):'Retreat',(974,18):'The End',
      (978,6):'Invite|Drop|Back|OK',(978,41):'Skills to Learn',(978,42):'Briefing',
      (978,43):'Target Info',(978,44):'Special',(980,50):'E',(990,1):'HP',
      (1273,0):'Ikedaya Incident',(1273,2):'Ikedaya Incident',(1274,7):'Slay!'}
for idx in (3,13,28):TEXT[987,idx]='P1 Red|P2 White|P1|P2'
for key in ((985,76),(987,60)):TEXT[key]='Auto|Others'
for j,letter in enumerate('DDOEONNE'):TEXT[1275,j]=letter

def render(i,j,raw,w,h,t,s,palette):
    if s!=TEXT[i,j]:raise ValueError((i,j,s))
    if (i,j)==(978,6):return compile_label(raw,w,h,t,'T963.011',s)
    if i==1274:return event_art.render(1391,7,raw,w,h,t,s,palette)
    if i==987 and j!=60:
        p=s.split('|')
        source='|'.join(p[:2]+['CPU White']+p[2:]+['CPU'])
        return trials.render(985,5,raw+bytes(w*24),w,72,t,source)[:w*h]
    a=np.zeros((h,w),'u1')
    if i in (963,978):
        ink=[14,9,5,3,1] if i==963 else [14,10,8,3,1]
        rotate(a,s,27 if j==44 else 19,ink)
    elif i==970:
        stamp(a,(1,0,w-2,h),s,'compact',16,[175,120,59,25,1],138)
    elif i==974:
        for k,word in enumerate(s.split()):
            # This appears on dark wood. Index 255 is opaque black.
            stamp(a,(0,14+k*70,w,70),word,'emphasis',70,[201,91,33,4,1],255)
    elif i==980:
        y,x=np.mgrid[:h,:w]
        rad=(x-11.5)**2+(y-11.5)**2
        a[rad<=132]=7
        a[(rad>=84)&(rad<=109)]=15
        stamp(a,(2,2,20,20),s,'heading',19,[9,10,13,14,15])
    elif i in (985,987):
        # Keep the four family crests and the Shinsengumi standard.
        r=np.frombuffer(raw,'u1')
        a[:]=np.stack([r&15,r>>4],axis=1).reshape(h,w)
        for (x,y),label in zip([(240,0),(160,72)],s.split('|'),strict=True):
            # The existing foreground draws the actual names 46px from
            # the left. Keep these marks inside the first 41px.
            area=a[y:y+64,x:x+72]
            area.fill(0)
            yy,xx=np.mgrid[0:64,0:72]
            if label=='Auto':
                stamp(area,(2,6,40,52),'?','heading',46,[15,11,8,6,3])
            else:
                for cx in (9,22,35):
                    area[(xx-cx)**2+(yy-32)**2<=20]=3
    elif i==990:
        stamp(a,(0,0,w,h),s,'heading',22,[8,6,4,2,1],9)
    elif i==1273:
        # Both layers carry the same title, the second one is a soft shadow.
        rotate(a,s,35,1)
        if j==2:
            alpha=np.asarray(Image.fromarray(a*255).filter(ImageFilter.GaussianBlur(3)))
            a=np.select([alpha>102,alpha>65,alpha>30,alpha>8],[1,4,6,7],0).astype('u1')
    elif i==1275:
        # Four 64px letters with a second, larger glow plane, in native order.
        b=np.zeros((64,56),'u1')
        stamp(b,(0,0,56,64),s,'heading',58,1)
        mask=np.zeros_like(a)
        mask[(h-64)//2:(h+64)//2,(w-56)//2:(w+56)//2]=b
        if j in (1,4,5,7):
            alpha=np.asarray(Image.fromarray(mask*255).filter(ImageFilter.GaussianBlur(3)))
            a=np.select([alpha>150,alpha>90,alpha>40,alpha>16],[6,1,3,2],0).astype('u1')
        else:
            a[np.asarray(Image.fromarray(mask).filter(ImageFilter.MaxFilter(3)))!=0]=5
            a[mask!=0]=12
    else:raise ValueError((i,j))
    if not a.any():raise ValueError((i,j))
    if t==5:return a.tobytes()
    if t!=4:raise ValueError((i,j,t))
    return (a[:,::2]|(a[:,1::2]<<4)).tobytes()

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
    print(len(rows),'labels')
    if write:save(EN/'extra_labels.json',rows)
if __name__=='__main__':prepare('--write' in sys.argv)
