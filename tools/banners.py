"""Combat callouts matched to the Edit Arts list by the original lettering."""
import sys
import numpy as np
from noto import face as noto_face
from records import EN,load,save,fingerprint
from disc import entry,unpack,hdr
from tim2 import pictures
from arts import TEAM

# Member 1026 repeats 1025. Two sets of capture outcomes each have their
# own artwork. Neither uses the Roman numeral shown by the move list.
ORDER=(25,26,27,28,31,32,29,30,33,34,35,46,49,51,50,44,52,54,47,48,
       45,53,55,7,7,8,9,10,11,12,13,14,15,16,17,20,21,18,19,22,23,24,
       36,38,39,43,42,40,41,37,0,1,2,3,4,5,6)
OUTCOMES={1018:'Capture Successful',1019:'Capture Failed',
          1023:'Capture Successful',1024:'Capture Failed'}

def artwork():
    names={r['id']:r['en'] for r in load(EN/'edit_arts.en.json')}
    for i,idx in enumerate(ORDER,1002):
        s=names[f'E{TEAM+idx*176:06X}']
        small,separator,large=s.partition(' - ')
        if i in OUTCOMES:yield i,0,OUTCOMES[i]
        elif idx==36:yield i,0,s
        elif separator:
            yield i,0,large
            yield i,2,small
        else:yield i,0,s

def fit(s,w,h,face,top):
    low,high=10,top
    while low<high:
        mid=(low+high+1)//2
        mw,mh=noto_face(face,mid).getmask(s,mode='L').size
        if mw<=w and mh<=h:low=mid
        else:high=mid-1
    font=noto_face(face,low)
    m=font.getmask(s,mode='L')
    if m.size[0]>w or m.size[1]>h:raise ValueError(s)
    return np.array(m).reshape(m.size[1],m.size[0])

def render(i,j,raw,w,h,t,s):
    if t!=4 or (w,h)!=((160,32) if j==2 else (480,144)) or not any(raw):
        raise ValueError((i,j,w,h,t))
    a=np.zeros((h,w),'u1')
    if i in OUTCOMES:
        # The two halves animate independently. Only columns 43:240
        # and 240:433 are sampled in the failure animation.
        left,right=s.split()
        size=44 if right=='Failed' else 33
        font=noto_face('emphasis',size)
        for k,word in enumerate((left,right)):
            mask=font.getmask(word,mode='L')
            mw,mh=mask.size
            x=235-mw if k==0 else 245
            if x<47 or x+mw>429:raise ValueError((word,x,mw))
            y=83+font.getbbox(word)[1]-font.getmetrics()[0]
            a[y:y+mh,x:x+mw]=(np.array(mask).reshape(mh,mw)*15+127)//255
        lines=[]
    elif j==2:
        lines=[fit(s.upper(),154,28,'heading',29)]
    else:
        s=s.replace(' - ',' ')
        lines=[fit(s,462,128,'emphasis',137)]
        if lines[0].shape[0]<44 and ' ' in s:
            words=s.split()
            k=min(range(1,len(words)),key=lambda k:abs(len(' '.join(words[:k]))-len(' '.join(words[k:]))))
            lines=[fit(' '.join(part),462,60,'emphasis',72) for part in (words[:k],words[k:])]
    y=(h-sum(m.shape[0] for m in lines)-6*(len(lines)-1))//2
    for m in lines:
        mh,mw=m.shape
        x=(w-mw)//2
        # Four tight three-sector members use fewer opacity steps.
        if hdr(i)[2]==3:a[y:y+mh,x:x+mw]=((m*5+127)//255)*3
        else:a[y:y+mh,x:x+mw]=(m*15+127)//255
        y+=mh+6
    return (a[:,::2]|(a[:,1::2]<<4)).tobytes()

def records():
    from archive import repack
    labels={(i,j):s for i,j,s in artwork()}
    for i in range(1002,1059):
        d=bytearray(unpack(entry(i)))
        for j,(_,w,h,t,o,n,p,c) in enumerate(list(pictures(d))):
            if j==1:continue
            raw=bytes(d[o:o+n])
            if not any(raw):
                if j!=2 or (i,j) in labels:raise ValueError((i,j))
                continue
            s=labels.pop((i,j))
            d[o:o+n]=render(i,j,raw,w,h,t,s)
            yield dict(id=f'T{i}.{j:03}',offset=o,w=w,h=h,sig=fingerprint(raw),
                       en=s,status='reviewed',move=ORDER[i-1002])
        packed=repack(i,bytes(d))
        print(i,len(packed),'of',hdr(i)[2]*2048)
    if labels:raise ValueError(labels)

if __name__=='__main__':
    rows=list(records())
    print(len(rows),'combat graphics')
    if '--write' in sys.argv:save(EN/'banners.json',rows)
