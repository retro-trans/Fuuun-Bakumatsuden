"""Member 982 tiles. Draw in each original palette, including highlight variants."""
import numpy as np
from labels import stamp

def compile_art(raw,w,h,t,j,words):
    def put(box,s,size,fg,edge=None,font='compact'):
        stamp(data,box,s,font,size,fg,edge)
    if t==5:
        assert j in (137,139,166)
        data=np.zeros((h,w),dtype='u1')
        for y,s in zip((3,53),words[0].split(),strict=True):
            put((5,y,110,47),s,38,[17,38,70,112,144,240],29,'heading')
        return data.tobytes()
    data=np.zeros((h,w),dtype='u1')
    pixels=np.frombuffer(raw,'u1').reshape(h,w//2)
    data[:,::2]=pixels&15
    data[:,1::2]=pixels>>4
    if j in (12,29,46,66,116,145,173):
        if h==24:
            data[1:21,2:20]=12
            put((1,2,19,18),'XP',12,[8,7,6,5,3,2,1])
        else:
            data[3:25,3:22]=11
            put((3,3,19,22),'XP',12,[7,4,5,6,2,1])
    elif j in (209,210,211):
        # These tiles span the bottom of one diagram in order 210,211,209.
        # Draw over the words that straddle seams. Leave all three markers intact.
        pos={210:0,211:56,209:112}[j]
        strip=np.zeros((h,216),dtype='u1')
        for x,width,s in [(49,30,'You'),(103,34,'Ally'),(162,27,'Foe')]:
            a=max(pos,x)
            b=min(pos+w,x+width)
            if b<=a:continue
            data[2:19,a-pos:b-pos]=data[2:19,25:26] if j!=209 else data[2:19,74:75]
            stamp(strip,(x,1,width,19),s,'compact',15,[11,8,5,2,1])
        layer=strip[:,pos:pos+w]
        data[layer!=0]=layer[layer!=0]
    elif j==212:
        # Keep the original left-to-right shading of the paper below the lettering.
        for y in range(6,166):
            data[y,8:51]=data[169+(y%13),8:51]
        line=np.full((26,155),255,dtype='u1')
        stamp(line,(0,0,155,26),words[0],'compact',19,[6,4,2,1,0],15)
        mask=np.rot90(line,-1)
        dst=data[8:163,13:39]
        dst[mask!=255]=mask[mask!=255]
    elif j==272:
        for y,s in zip((0,24),words,strict=True):
            data[y+1:y+22,27:109]=data[y+1:y+22,25:26]
            put((26,y,84,23),s,17,[3,5,8,10,11],1,'heading')
    else:
        data.fill(0)
        if j in (3,20,37,78,96,128,157):
            for i,s in enumerate(words):
                put((i%2*36,i//2*18,36,18),s,14,[1,2,3,3])
        elif j in (13,30,47):
            for i,s in enumerate(words):
                put((0,i*16,48,16),s,14,[3,7,11,15])
        elif j in (72,92,122,151,323):
            for i,s in enumerate(words):
                x,y,width=[(0,0,20),(21,0,51),(0,18,32),(36,18,36),(0,38,30)][i]
                put((x,y,width,18),s,14,[3,7,11,15])
        elif j in (52,53,54,57):
            put((1,0,w-2,h-3),words[0],23,[2,4,8,12,14,15],1,'heading')
        elif j in (6,7,8,23,24,25,40,41,42):
            put((4,2,w-11,h-4),words[0],39,[1,3,4,9,11,12],1,'heading')
        elif j==102:
            for i,s in enumerate(words):
                put((i*50,0,49,20),s,15,[5,6,8,4,1])
        elif j==214:
            for i,s in enumerate(words):
                put((0,i*26,[65,81,81,83][i],26),s,16,[6,9,12,14,15],2)
        elif j in (226,327,349):
            put((0,0,22,22),words[0],19,[2,6,10,13,15],4)
        elif j in (239,360):
            put((0,0,54,18),words[0],16,[1,2,3,5,6,7])
        elif j in (240,241):
            put((0,0,w,36),words[0],23,[9,11,13,15,3,1],8,'heading')
        elif j in (242,243,245,248,249):
            put((0,0,{242:38,243:26,245:62,248:53,249:63}[j],21),words[0],18,[3,7,11,14,15],3)
        elif j in (276,297):
            boxes=[(0,0,42),(42,0,72),(0,23,35),(35,23,40),(0,46,57),(57,46,56),(0,69,114)]
            # A locked skill initially draws both condition labels. The cut
            # rectangle starts 16 pixels to the left of the stance rectangle.
            if j==297:
                if words[1]!=words[5]:raise ValueError('Conflicting skill conditions')
                boxes[1]=(58,0,56)
            for (x,y,l),s in zip(boxes,words,strict=True):
                put((x,y,l,22),s,17,[5,9,12,14,15],5)
        else:raise ValueError(j)
    return (data[:,::2]|(data[:,1::2]<<4)).tobytes()
