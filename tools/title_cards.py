"""Compile the paired title and ink layers. Keep each picture's native CLUT."""
from noto import face as noto_face
from PIL import Image,ImageDraw,ImageFilter
import numpy as np
from records import EN,save,load,fingerprint
from tim2 import pictures
from disc import unpack,entry
import sys

# Story scenes in disc order. Integers also occur in the T1148 event menu.
CHAPTERS=['The Sakuradamon Incident',6,8,11,35,38,19,34,36,
          'The Roshigumi Form',13,16,'The Aburanokoji Incident',37]

def titles():
    names={t['id']:t['en'] for t in load(EN/'legends.en.json')}
    def event(j):return names[f'T1148.{j:03}']
    for j in range(42):
        for i in (1482+j*2,1483+j*2):yield i,0,event(j)
    for i,name in enumerate(CHAPTERS,1417):
        for j in [0,2]:yield i,j,event(name) if type(name)==int else name
    for j in [3,4]:yield 992,j,event(0)
    yield 992,5,'Next|Back'

def title_mask(s):
    phrases={'The Sakuradamon Incident':['The','Sakuradamon','Incident'],
        'The Aburanokoji Incident':['The','Aburanokoji','Incident'],
        'Toba-Fushimi':['Toba-','Fushimi'],'Satsuma-Choshu':['Satsuma-','Choshu']}
    lines=phrases.get(s,[])
    if not lines:
        for word in s.split():
            if word in ('of','on','at','a') and lines:lines[-1]+=' '+word
            else:lines.extend(phrases.get(word,[word]))
    assert ' '.join(lines).replace('- ','-')==s
    img=Image.new('L',(640,1184))
    draw=ImageDraw.Draw(img)
    step=166
    for k,line in enumerate(lines):
        pt=126 if len(lines)>1 else 144
        if line in ('The','A'):pt=92
        f=noto_face('heading',pt)
        x,y,r,b=draw.textbbox((0,0),line,font=f)
        layer=Image.new('L',(r-x,b-y))
        ImageDraw.Draw(layer).text((-x,-y),line,font=f,fill=255)
        if layer.width>608:
            layer=layer.resize((608,max(72,round(layer.height*608/layer.width))),Image.Resampling.LANCZOS)
        img.paste(layer,((640-layer.width)//2,592+step*(2*k+1-len(lines))//2-layer.height//2))
    for y in (592-step*len(lines)//2-26,592+step*len(lines)//2+26):
        draw.polygon([(320,y-16),(336,y),(320,y+16),(304,y)],fill=255)
        for sign in (-1,1):
            a=320+sign*32
            draw.polygon([(a,y-4),(a+sign*197,y),(a,y+4)],fill=255)
    return img.resize((160,296),Image.Resampling.LANCZOS)

def compile_card(group,j,text,raw,palette):
    if (group,j)==(992,5):
        from labels import stamp
        data=np.empty((16,104),dtype='u1')
        packed=np.frombuffer(raw,'u1').reshape(16,52)
        data[:,::2]=packed&15
        data[:,1::2]=packed>>4
        for x,l,s in zip([21,75],[31,29],text.split('|'),strict=True):
            data[:,x:x+l]=0
            stamp(data,(x,0,l,16),s,'compact',13,[10,9,8,7,6,5],11)
    else:
        assert len(raw)==23680 and palette[63]==0
        shade=(group==992 and j==3 or 1417<=group<=1430 and j==2 or group>=1482 and group%2)
        mask=title_mask(text)
        if shade:mask=mask.filter(ImageFilter.GaussianBlur(1.25))
        # Match the original dark ink for solid letters. Transparent is index 15.
        colors=np.frombuffer(palette[:64],'u1').reshape(16,4).astype(int)
        main=int(np.argmin(colors[:,:3].sum(axis=1)+8*(128-colors[:,3])))
        lut=np.array([min(range(16),key=lambda t:abs(colors[t,3]*255-v*128)+colors[t,:3].sum()*4)
                      for v in range(256)],dtype='u1')
        lut[:28]=15
        lut[225:]=main
        data=lut[np.asarray(mask)]
    return (data[:,::2]|(data[:,1::2]<<4)).tobytes()

if __name__=='__main__':
    rows=[]
    for i,j,en in titles():
        d=unpack(entry(i))
        p,w,h,t,o,n,pal,c=list(pictures(d))[j]
        assert t==4 and c==3 and (w,h)==((104,16) if (i,j)==(992,5) else (160,296))
        raw=d[o:o+n]
        plane=compile_card(i,j,en,raw,d[o+n:o+n+pal])
        key=f'T{i}.{j:03}'
        if i in (1482,1417,992):print(key,en,len(plane))
        assert len(plane)==n
        rows.append(dict(id=key,sig=fingerprint(raw),en=en,status='reviewed'))
    print(len(rows),'title records')
    path=EN/'title_cards.json'
    if path.exists() and load(path)!=rows:raise ValueError('Review existing translations first')
    if '--write' in sys.argv:save(path,rows)
