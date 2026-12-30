"""Secondary options and slot displays, diagnostic labels and archive thumbnails."""
import struct,sys
from noto import face as noto_face
from records import EN,elf,u,DELTA,fixed_fields,save,fingerprint
from disc import hdr,unpack,entry
from tim2 import pictures
from archive import repack

SETTINGS=0x393038
STOPS=[0x38,0x40,0x48,0x50,0x58,0x60,0x70,0x80,0x88,0x98,0xa8,0xb8,0xc8]
OPTIONS=['Enemy HP','Enemy Name','Enemy Info','Map','Lock-on','Ally Info',
         'Clash Bar','Rumble','BGM Volume','SFX Volume','Defaults','Done']
FIXED={
    0x2b7b34:(20,'Kondo Wounded'),0x33dd60:(16,'Slayer'),0x33dd70:(16,'don'),
    0x3930c8:(8,'Show'),0x3930d0:(8,'Hide'),0x3930d8:(8,'On'),0x3930e0:(8,'/'),
    0x394af8:(24,'Team Move Viewer'),
    0x398530:(32,'Slot %s  Corrupt data'),0x398550:(32,'Slot %s  Empty'),
    0x398570:(16,'Slot %s  %s %s'),0x398580:(8,'Restor.'),0x398588:(8,'Shogun.'),
    0x398590:(16,'Day %s%s'),0x3985b0:(24,'%s Ch. %s  %s'),0x3985c8:(8,'Day 99')}
for i in range(10):FIXED[0x3984c8+8*i]=(8,str(i))
for i,event in enumerate(['Mission start','Mission end','Mid-mission','Mission failure',
                          'Boss arrival','Boss retreat','Ally arrival','Ally retreat']):
    FIXED[0x37ac70+32*i]=(32,'%p000'+event+' event test')
THUMBS={1:'June 1853',3:'Katsu          Takechi|Sakamoto',4:'Kyoto',5:'Choshu',6:'Kyoto',
        12:'Seven Nobles Flee to Choshu',30:'Second Choshu Campaign',31:'Tokugawa Yoshinobu'}

def fields():
    if struct.unpack_from('<8I',elf,0x2a2910-DELTA)!=tuple(range(0x37ac70,0x37ad70,32)):
        raise ValueError('Event test pointers')
    for i,(start,end) in enumerate(zip(STOPS,STOPS[1:])):
        a=0x393000+start
        ref=0x3546f0+i*4
        if u(elf,ref-DELTA)!=a:raise ValueError(hex(ref))
        r,=fixed_fields([(a,'secondary_option',end-start)])
        yield {**r,'refs':[ref]}
    yield from fixed_fields((a,'secondary_label',n) for a,(n,s) in FIXED.items())

def options(d,rows):
    # Both pause sliders index the same 11 fixed-stride, full-width glyph strings.
    for level in range(11):
        off=0x3544a0-DELTA+25*level
        cells=b'\x81\xa1'*level+b'\x81\x40'*(10-level)
        if d[off:off+25]!=b'\x8f\xac'+cells+b'\x91\xe5\0':
            raise ValueError(('Pause volume',level))
        d[off:off+24]=b'\x81\x7c'+cells+b'\x81\x7b'
    pool=bytearray(0x3930c8-SETTINGS)
    pos=0
    loc={}
    for r in fields():
        if not r['refs']:continue
        key=r['id']
        t=rows[key]
        if t['sig']!=r['sig'] or not t['en'].isascii() or not t['en'].isprintable() or '%' in t['en']:raise ValueError(key)
        raw=t['en'].encode()
        if len(raw)>10 or pos+len(raw)>=len(pool):raise ValueError(key)
        pool[pos:pos+len(raw)]=raw
        struct.pack_into('<I',d,r['refs'][0]-DELTA,SETTINGS+pos)
        loc[key]=dict(address=SETTINGS+pos,refs=r['refs'])
        pos+=(len(raw)+4)&~3
    d[SETTINGS-DELTA:0x3930c8-DELTA]=pool
    return loc

def render(raw,pal,text):
    # A1555 CLUT with the standard 8/16 swap. Only touch the two black bars.
    if len(raw)!=160*112 or len(pal)!=512:raise ValueError('Thumbnail format')
    d=bytearray(raw)
    def rgb(i):
        slot=(i&~24)|((i&8)*2)|((i&16)//2)
        v=struct.unpack_from('<H',pal,slot*2)[0]
        if not v&32768:raise ValueError('Unexpected alpha')
        return [(v>>s)&31 for s in (0,5,10)]
    colors=[rgb(i) for i in range(256)]
    ink=min(range(256),key=lambda i:sum((v-31)**2 for v in colors[i]))
    lines=text.split('|')
    if len(lines)>2:raise ValueError(text)
    for line,y in zip(lines,[2,95] if len(lines)==2 else [95]):
        font=noto_face('compact',9)
        m=font.getmask(line,mode='L')
        w,h=m.size
        if w>150 or h>10:raise ValueError((line,w,h))
        left=(152-w)//2
        for j,a in enumerate(m):
            if a<108:continue
            k=(y+j//w)*160+left+j%w
            if any(colors[raw[k]]):raise ValueError(('Picture overlap',k))
            d[k]=ink
    return bytes(d)

def prepare(write):
    tr={0x393000+s:v for s,v in zip(STOPS,OPTIONS)}
    tr.update({a:v for a,(n,v) in FIXED.items()})
    rows=[]
    for r in fields():
        en=tr[r['addr']]
        if not r['refs'] and len(en)>=r['slot']:raise ValueError((en,r['slot']))
        rows.append({**r,'en':en,'status':'reviewed'})
    options(bytearray(elf),{r['id']:r for r in rows})
    raw=unpack(entry(1164))
    d=bytearray(raw)
    pics=list(pictures(raw))
    for j,s in THUMBS.items():
        _,w,h,t,o,n,pal,c=pics[j]
        body=raw[o:o+n]
        d[o:o+n]=render(body,raw[o+n:o+n+pal],s)
        rows.append(dict(id=f'T1164.{j:03}',sig=fingerprint(body),en=s,status='reviewed'))
    print(len(rows),'records',rows[0]['id'],rows[0]['en'],rows[-1])
    print('Member 1164',len(repack(1164,bytes(d))),'of',hdr(1164)[2]*2048)
    if write:save(EN/'archive_extras.json',rows)

if __name__=='__main__':prepare('--write' in sys.argv)
