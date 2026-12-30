"""Fixed-size result, loading, timer and color adjustment graphics."""
import sys
import numpy as np
from disc import entry,unpack
from records import EN,save,fingerprint
from labels import stamp
from tim2 import pictures
import trials

def artwork():
    for j,label in enumerate(('Yellow','Back',"See your TV manual for help|adjusting the colors.",
                              'Blue','Cyan','Green','Magenta','Red','White')):
        yield 966,j,label
    for j,label in enumerate(('Quit Challenge and return to the title screen.',
                              'Choose another mission.',
                              'Choose new fighters for this mission.',
                              'Try this mission again.'),16):
        yield 991,j,label
    yield 991,22,'1|2|3|4|5'
    names=dict((a,s) for a,n,s in trials.text())
    for j,k in zip((28,29,30,31,33),(0,2,1,4,3)):
        yield 991,j,names[0x398428+8*k]
    yield 991,34,next(s for i,j,s in trials.artwork() if (i,j)==(986,36))
    for j in (38,41):yield 991,j,'Time|Fighter|Player 1|Player 2|Allies'
    yield 1000,80,'Time|sec'
    for i in (1069,1070):yield i,0,'Loading'
    yield 972,11,'Loading'
    yield 979,21,'Use the D-pad to move the screen.|Apply|Cancel|Reset'
    yield 991,24,'Ranks'
    yield 1062,3,'This game is still in development.|You may encounter unexpected problems.|The final game may differ from this version.'
    yield 1062,4,'This game is still in development.|You may encounter unexpected problems.|We cannot replace this disc, even if|the game fails to run.'
    for j in (0,1):
        yield 1066,j,'White|Yellow|Cyan|Green|Magenta|Red|Blue|See your TV manual for help|adjusting the colors.|Back'

PICTURES={(i,j) for i,j,s in artwork()}

def panel(i,j,raw,w,h,s):
    a=np.frombuffer(raw,'u1').reshape(h,w).copy()
    parts=s.split('|')
    if i==979:
        # Preserve the original circle, cross and START images.
        for (x,y,l,b),label in zip(((16,16,354,24),(33,41,84,23),(147,41,84,23),
                                    (292,41,81,23)),parts,strict=True):
            a[y:y+b,x:x+l]=np.tile(a[64:70,x:x+l],(4,1))[:b]
            stamp(a,(x,y,l,b),label,'heading',18,[74,58,41,30,27])
    elif i==991:
        # The heading is baked into the brush stroke. Copy unlettered
        # sections from both sides of the same stroke.
        a[3:42,52:128]=np.tile(a[3:42,129:167],(1,2))
        stamp(a,(34,3,112,39),s,'heading',24,[44,24,8,3,1],243)
    elif i==1066:
        # Two halves in right-to-left order, with the same indexed palette.
        # Green and both instructions cross the seam.
        board=np.zeros((h,640),'u1')
        for k,label in enumerate(parts[:7]):
            stamp(board,(6+90*k,8,88,32),label,'compact',19,130 if k<4 else 110)
        for k,label in enumerate(parts[7:9]):
            stamp(board,(82,366+29*k,476,29),label,'compact',22,37)
        stamp(board,(593,408,40,26),parts[9],'compact',15,37)
        layer=board[:,0:320] if j else board[:,320:]
        a[10:38]=a[7]
        a[366:425,:]=a[365]
        if not j:
            src=np.frombuffer(raw,'u1').reshape(h,w)
            a[405:437,254:273]=src[405:437,254:273]
            a[425:436,273:314]=134
        a[layer!=0]=layer[layer!=0]
    else:raise ValueError((i,j))
    return a.tobytes()

def render(i,j,raw,w,h,t,s):
    if t==5:return panel(i,j,raw,w,h,s)
    if t!=4:raise ValueError((i,j,t))
    if (i,j)==(991,34):return trials.render(986,36,raw,w,h,t,s)
    r=np.frombuffer(raw,'u1')
    a=np.stack((r&15,r>>4),axis=-1).reshape(h,w)
    parts=s.split('|')
    if i==966:
        if j==1:
            a[:,16:]=10
            stamp(a,(16,0,32,24),s,'compact',14,[8,6,3,1])
        elif j==2:
            a.fill(0)
            for k,label in enumerate(parts):
                stamp(a,(0,28*k,320,28),label,'compact',23,[4,7,10,13,15])
        else:
            # Each swatch is a different width. Keep the color and alpha
            # outside the native text area, even under the longest label.
            x=np.flatnonzero(a[0,:])[0].item()
            a[:,x:w-x]=1
            ink=[4,7,10,13,13 if j==8 else 14 if j==0 else 15]
            stamp(a,(x,0,w-2*x,h),s,'compact',17,ink)
    else:
        a.fill(0)
        if i==1000:
            # Sprite 6 samples u0-22,v0-20. Sprite 7 samples u0-22,v21-38.
            for label,(y,height) in zip(parts,[(0,20),(21,17)],strict=True):
                # Condense the four-letter heading to its 22-pixel cell.
                width=29 if y==0 else 22
                tmp=np.zeros((height,width),'u1')
                stamp(tmp,(0,0,width,height),label,'compact',13,[6,10,13,15,15],1)
                from PIL import Image
                a[y:y+height,:22]=np.asarray(Image.fromarray(tmp).resize((22,height),Image.Resampling.BOX))
        elif i in (972,1069,1070):
            trials.rotate(a,s,20,[3,6,9,12,15])
        elif i==1062:
            for k,label in enumerate(parts):
                stamp(a,(0,26*k,w,26),label,'compact',22,[3,7,10,13,15])
        elif j in range(16,20):
            stamp(a,(0,0,w-6,18),s,'compact',18,[2,3,5,6,7])
        elif j==22:
            for k,label in enumerate(parts):
                stamp(a,(40*k,0,40,24),label,'heading',23,[15,13,12,11,9],15)
        elif j in (28,29,30,31,33):
            stamp(a,(0,0,w,h),s,'heading',30,[6,4,3,2,1],9)
        elif j in (38,41):
            for k,label in enumerate(parts):
                stamp(a,(0,24*k,w,24),label,'heading',19,[6,4,3,2,1],8)
        else:raise ValueError((i,j))
    return (a[:,::2]|(a[:,1::2]<<4)).tobytes()

def records():
    cache={i:unpack(entry(i)) for i in {k for k,j in PICTURES}}
    for i,j,s in artwork():
        d=cache[i]
        _,w,h,t,o,n,*_=list(pictures(d))[j]
        raw=d[o:o+n]
        data=render(i,j,raw,w,h,t,s)
        if len(data)!=n or data==raw:raise ValueError((i,j))
        yield dict(id=f'T{i}.{j:03}',offset=o,w=w,h=h,sig=fingerprint(raw),en=s,status='reviewed')

if __name__=='__main__':
    rows=list(records())
    for r in rows:print(r['id'],r['en'])
    if '--write' in sys.argv:save(EN/'mode_results.json',rows)
