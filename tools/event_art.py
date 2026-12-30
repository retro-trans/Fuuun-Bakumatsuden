"""Mission orders, clothing rewards, locations and tournament overlays."""
import sys
import numpy as np
from PIL import Image,ImageFilter
from records import save,EN,load,fingerprint
from disc import entry,unpack,hdr
from tim2 import pictures
from archive import repack
from banners import fit

ORDERS={1383:'Defeat!',1384:'Repel!',1385:'Capture!',1388:'Win!',1389:'Purge!',
        1390:'Divine Justice!',1391:'Slay!'}
PLACES=['Tenmaya','Ishikuraya','Harimaya','Teradaya','Katsu Estate','Ikedaya',
        'Outside Takatsukasa','Komatsu Manor','Hamaguri Gate','Ko-Chiba Dojo',
        'Omiya','Outside British Legation','Kyohoji','Later','Hours Later']
FIGHTERS=['Ueda Umanosuke','Fujiura Tetsugoro','Hoshino Kikunosuke','Katsura Kogoro',
          'Oka Sanjuro','Sakamoto Ryoma','Takataki Chiyonosuke','Aozasa Katsukichi']

def artwork():
    for i,s in ORDERS.items():yield i,7,s
    for i,verb,item in [(1392,'Wear robes','Robes'),(1393,'Wear suit','Suit')]:
        yield i,8,verb
        yield i,9,'A gift from Tsuyukusa'
        yield i,10,item
    for j,s in enumerate(['Alert!','Special Mission Alert!','Mission','Special']):yield 1394,j,s
    for i,s in enumerate(PLACES,1397):yield i,0,s
    yield 1416,0,'Yoshidaya'
    for i,title in enumerate(['Round 1','Round 2','Final','Champion'],1412):
        for j,s in enumerate(FIGHTERS,3):yield i,j,s
        yield i,12,title

PICTURES={(i,j):s for i,j,s in artwork()}

def paste(a,m,x,y):
    h,w=m.shape
    if x<0 or y<0 or x+w>a.shape[1] or y+h>a.shape[0]:raise ValueError((x,y,w,h))
    a[y:y+h,x:x+w]=m

def vertical(s,w,h):
    # Read from top to bottom along the banner. Rotate once after layout.
    plane=np.zeros((w,h),'u1')
    lines=[s]
    if ' ' in s and (len(s)>13 or h<90):lines=s.split(' ',1)
    pitch=(w-2)//len(lines)
    for k,line in enumerate(lines):
        mask=fit(line,h-8,pitch-2,'compact',22)
        mh,mw=mask.shape
        paste(plane,mask,(h-mw)//2,1+pitch*k+(pitch-mh)//2)
    return np.rot90(plane,-1).copy()

def special(word):
    a=np.zeros((80,136),'u1')
    m=fit(word,111,52,'emphasis',31)
    paste(a,m,(136-m.shape[1])//2,40-m.shape[0]//2+(3 if word=='Special' else 0))
    return a

def render(i,j,raw,w,h,t,s,palette):
    if t!=4 or len(raw)*2!=w*h or len(palette) not in (64,128) or not any(raw):raise ValueError((i,j,w,h,t))
    if not s.isascii() or not s.isprintable():raise ValueError(s)
    alpha=np.frombuffer(palette[:64],'u1')[3::4].astype('i4')
    if alpha[0] or max(alpha)<120:raise ValueError((i,j,'alpha'))
    m=np.zeros((h,w),'u1')
    if i in ORDERS:
        words=s.split()
        pitch=67
        for k,word in enumerate(words):
            line=fit(word,112,60,'heading',54)
            if line.shape[0]<28:
                line=np.array(Image.fromarray(line.astype('u1')).resize((line.shape[1],32)))
            paste(m,line,(w-line.shape[1])//2,(h+pitch*(2*k+1-len(words))-line.shape[0])//2)
        edge=np.array(Image.fromarray(m).filter(ImageFilter.MaxFilter(7)))
        red=max(range(1,16),key=lambda k:palette[k*4]*alpha[k])
        a=np.where(m>=108,1,np.where(edge>=116,red,0)).astype('u1')
    elif i in (1392,1393):
        line=fit(s,w-5,h-5,'compact',19)
        paste(m,line,0,(h-line.shape[0])//2)
        a=np.array([0,1,2,3,5,6,7],dtype='u1')[(m.astype('i4')*6+127)//255]
    elif i>=1397 and j!=12:
        m=vertical(s,w,h)
        # Keep the dark outline on the lightest backgrounds with a two-step edge.
        edge=np.array(Image.fromarray(m).filter(ImageFilter.MaxFilter(3)))
        a=np.where(edge>=96,6,0)
        a=np.where(m>28,7+(m.astype('i4')*8+127)//255,a).astype('u1')
    else:
        if i==1394 and j==1:
            if s!='Special Mission Alert!':raise ValueError(s)
            m=np.hstack([special(x)[:,4:132] for x in s.split()])
            m=np.array(Image.fromarray(m).filter(ImageFilter.GaussianBlur(3)))
            m=np.minimum(255,m.astype('i4')*2).astype('u1')
        elif i==1394:m=special(s)
        else:
            line=fit(s,w-16,h-12,'emphasis',55)
            paste(m,line,(w-line.shape[1])//2,(h-line.shape[0])//2)
        ink=max(range(1,16),key=lambda k:alpha[k]*(40+k))
        a=np.array([min(range(16),key=lambda k:abs(alpha[k]-v//2)) if v<215 else ink
                    for v in range(256)],'u1')[m]
    return (a[:,::2]|(a[:,1::2]<<4)).tobytes()

def prepare(write):
    rows=[]
    for i in sorted({i for i,j in PICTURES}):
        d=bytearray(unpack(entry(i)))
        pics=list(pictures(d))
        for (idx,j),s in PICTURES.items():
            if idx!=i:continue
            _,w,h,t,o,n,pal,c=pics[j]
            raw=bytes(d[o:o+n])
            d[o:o+n]=render(i,j,raw,w,h,t,s,d[o+n:o+n+pal])
            rows.append(dict(id=f'T{i}.{j:03}',sig=fingerprint(raw),w=w,h=h,offset=o,en=s,status='reviewed'))
        packed=repack(i,bytes(d))
        print(i,len(packed),'of',hdr(i)[2]*2048,rows[-1]['en'])
    print(len(rows),'records',rows[0]['id'],rows[-1]['id'])
    if write:save(EN/'event_art.json',rows)

if __name__=='__main__':prepare('--write' in sys.argv)
