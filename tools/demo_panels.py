"""Localize earlier presentation and menu panels, including split 16-bit CLUTs."""
from disc import entry,unpack,hdr
from records import EN,save,fingerprint
from tim2 import pictures
from archive import repack
from labels import stamp
from trials import rotate
import numpy as np
import sys

TEXT={
(1062,0):'Historical|Coming',
(1062,1):'Action|Jan. 20, 2005',
(1080,15):'Kyoto - Outside Hamaguri Gate',
(1080,18):'Protect a VIP|Guard the Estate|Battle of Toba-Fushimi|Special|Attack the Shinsengumi|Teradaya Raid|Key|Assassinate a VIP|Standard Mission       Allies  3',
(1081,17):'Mission Briefing|Word is that Choshu radicals|plan to kill one of our men,|Yamada Gonzaemon.|Escort him safely to the|pleasure quarter.|Confirm',
(1082,20):'Player Name (8 max.)|Ono-ha Itto|Saigo Takamori|Jigen|Available|Deploy',
(1082,22):'Nakamura Hanjiro|Katsura Kogoro|Sakamoto Ryoma|Nakaoka Shintaro|Takasugi Shinsaku|Saigo Takamori',
(1082,23):'Fame',
(1083,0):'Family    Given|Fame  +99|KOs  999|Harada Sanosuke|Bond  -99|KOs  999|Hijikata Toshizo|Bond  +99|KOs  999|Retreat|The latest portraits are missing.|OK|Back',
(1083,4):'Mission Aborted',(1083,5):'Mission Clear',(1083,6):'Mission Failed',
(1083,7):'Results|Total KOs|999|Time|59m 59s|Defeated|Family    Given|Fighter 1|Fighter 2|Others|Sample mission report.'}
for i in (1067,1068):
    TEXT[i,1]='Edit Arts|Edit Forms|Draw Skills|Learned Arts|Edit the two sword styles'
    TEXT[i,0]='you have equipped.|Move|OK|Back'
TEXT[1081,16]=TEXT[1080,15]

def colors(pal):
    if len(pal)==512:
        v=np.frombuffer(pal,'<u2').astype('i4')
        lut=np.stack([(v>>s&31)*255//31 for s in (0,5,10)]+[(v>>15)*255],axis=1)
    elif len(pal)==1024:
        lut=np.frombuffer(pal,'u1').astype('i4').reshape(-1,4)
        lut[:,3]=np.minimum(255,2*lut[:,3])
    else:raise ValueError(len(pal))
    n=np.arange(256)
    return lut[(n&~24)|((n&8)*2)|((n&16)//2)]

def render(i,j,raw,w,h,t,s,palette):
    if s!=TEXT[i,j] or t!=5 or not 0<=len(raw)-w*h<128:raise ValueError((i,j))
    src=np.frombuffer(raw[:w*h],'u1').reshape(h,w)
    a=src.copy()
    lut=colors(palette)
    parts=iter(s.split('|'))
    def ink(rgb):
        return int(np.argmin(np.sum((lut-[*rgb,255])**2,axis=1)))
    gold=ink((234,202,123))
    white=ink((231,223,205))
    brown=ink((47,29,18))
    black=ink((17,13,11))
    red=ink((103,28,17))
    blue=ink((39,32,88))
    paper=ink((196,185,158))
    def box(x,y,l,b,fg=0,bg=None,size=18,face='compact',outline=None,vertical=False):
        area=a[y:y+b,x:x+l]
        if area.shape!=(b,l):raise ValueError((i,j,x,y,l,b))
        if bg is not None:area.fill(bg)
        label=next(parts)
        if vertical:rotate(area,label,size,fg,outline)
        else:stamp(area,(0,0,l,b),label,face,size,fg,outline)
    if i==1062:
        # The calligraphy and existing romanized title sit between the two bands.
        x=174 if j==0 else 0
        box(x,56,146,37,white,black,20,'heading')
        a[313:391,63 if j==0 else 0:320 if j==0 else 257]=black
        box(142 if j==0 else 0,313,178 if j==0 else 245,78,white,None,31,'heading')
    elif i in (1067,1068):
        if j==1:
            box(40,10,128,36,white,brown,23,'heading',black)
            for k in range(3):
                box(36,67+40*k,124,21,gold if not k else white,ink((46,44,34)),17)
            box(129,398,191,19,gold,ink((37,36,34)),16)
        else:
            box(0,398,155,19,gold,ink((37,36,34)),16)
            for x,l in [(141,38),(198,37),(256,37)]:box(x,419,l,20,white,black,13)
    elif (i,j) in ((1080,15),(1081,16)):
        # Reuse an unlettered part of the brush stroke.
        a[8:54,89:277]=np.tile(src[8:54,66:89],(1,9))[:,:188]
        box(52,9,234,44,gold,None,20,'heading',black)
    elif i==1080:
        for k in range(6):
            x=28+37*k
            fg=(black,black,red,black,blue,black)[k]
            a[33:234,x:x+25]=np.tile(src[33:234,x:x+2],(1,13))[:,:25]
            special=k in (2,4)
            box(x,34,25,145 if special else 192,fg,None,18,vertical=True)
            if special:box(x,181,25,53,white,fg,13,vertical=True)
        box(12,257,280,29,white,brown,17,'heading')
    elif i==1081:
        # Preserve the paper frame, back arrow and confirmation control.
        grain=src[4:260,8:40]
        a[4:260,41:286]=np.tile(np.hstack((grain[:,::-1],grain)),(1,4))[:,:245]
        a[219:260,41:286]=a[218:177:-1,41:286]
        box(50,12,230,42,brown,None,23,'heading')
        for k,y in enumerate([67,92,117,160,185]):box(33,y,250,25,black,None,17)
        box(105,293,98,20,white,ink((103,69,10)),17)
    elif (i,j)==(1082,20):
        for k in range(2):
            x=24+k*68
            box(x,34,28,206,black,ink((149,119,94)),17,vertical=True)
            box(x+33,34,27,163,gold,brown,19,vertical=True)
        box(165,58,49,153,ink((236,133,122)),ink((52,39,43)),22,outline=black,vertical=True)
        box(102,294,100,19,white,black,16)
    elif (i,j)==(1082,22):
        for k in range(6):
            x=22+43*k
            a[24:198,x:x+27]=np.tile(src[167:190,x:x+27],(8,1))[:174]
            box(x,25,27,170,black,None,18,vertical=True)
    elif i==1082:
        box(6,4,54,20,gold,black,16)
    elif j in (4,5,6):
        a.fill(0)
        fg=ink({4:(180,228,133),5:(255,204,75),6:(159,169,255)}[j])
        box(1,1,w-2,h-2,fg,None,22,'heading',black)
    elif j==0:
        for k in range(3):
            y=76+76*k
            box(62,y,218,24,black,ink((130,112,88)),17)
            box(68,y+38,87,26,gold,brown,15)
            box(173,y+38,113,26,gold,brown,15)
        box(0,227,50,63,white,black,14)
        box(0,398,279,21,gold,ink((37,36,34)),16)
        box(198,419,37,23,white,black,13)
        box(256,419,37,23,white,black,13)
    elif j==7:
        box(40,10,138,37,white,brown,23,'heading',black)
        for k,y in enumerate((139,179,222)):
            box(22,y,95,29,gold,brown,18)
            box(124,y,162,29,white,ink((46,41,32)),18)
        for y in (251,277,303):box(124,y,162,26,white,ink((46,41,32)),17)
        box(52,398,268,21,gold,ink((37,36,34)),16)
    else:raise ValueError((i,j))
    if next(parts,None) is not None:raise ValueError((i,j,s))
    return a.tobytes()+raw[w*h:]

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
        print(i,len(repack(i,bytes(d))),'of',hdr(i)[2]*2048,rows[-1]['en'][:64])
    print(len(rows),'development graphics')
    if write:save(EN/'demo_panels.json',rows)
if __name__=='__main__':prepare('--write' in sys.argv)
