"""Lossless game text tables. Japanese stays in ignored files."""
import collections,hashlib,json,re,struct,sys
from disc import ROOT,source,elf,u,hdr,entry,unpack
EN=ROOT/'work/translation/en'
DELTA=0xfff80
GROUPS={**{i:'dialogue' for i in range(1307,1335)},1432:'equipment',1433:'history',1434:'biographies',1435:'help',1436:'missions',1437:'recruitment',1438:'narration'}
TOKEN=re.compile(r'%p\d{3}|%%?[Cc]\d|\\0|%[sd]|%')
def fingerprint(raw):return hashlib.sha256(raw).hexdigest()[:20]
def save(p,data):p.write_text(json.dumps(data,ensure_ascii=False,indent=1)+'\n',encoding='utf8')
def load(p):return json.loads(p.read_text(encoding='utf8'))
def split(i,d):
    counted=i>=1432
    count=u(d) if counted else u(d)//4
    if count>10000:raise ValueError(i)
    offsets=struct.unpack_from(f'<{count}I',d,4 if counted else 0)
    cursor=4*(count+counted)
    for j,off in enumerate(offsets):
        if not off:yield None;continue
        if off!=cursor:raise ValueError((i,j,off,cursor))
        end=d.index(b'\0',off)
        raw=d[off:end]
        text=raw.decode('cp932')
        tokens=TOKEN.findall(text)
        row=dict(id=f'D{i}.{j:03}',offset=off,sig=fingerprint(raw),jp=text,tokens=tokens,
                 speaker=int(tokens[0][2:]) if tokens and tokens[0].startswith('%p') else None,
                 status='empty' if text in ('','\\0') else 'pending')
        if i==1437:
            row.update(speaker=u(elf,0x33dd80-DELTA+4*(j//4)),variant=j%4)
        yield row
        cursor=end+1
    if cursor!=len(d):raise ValueError((i,cursor,len(d)))
def join(i,rows,changes):
    # Rebuild the pointer list. Never pad individual translations to source lengths.
    data=bytearray((len(rows)+(i>=1432))*4)
    if i>=1432:struct.pack_into('<I',data,0,len(rows))
    for j,r in enumerate(rows):
        if not r:continue
        text=r['jp']
        if r['id'] in changes:
            t=changes[r['id']]
            if t['sig']!=r['sig'] or TOKEN.findall(t['en'])!=r['tokens'] or '\0' in t['en'] or not t['en'].isascii():
                raise ValueError(r['id'])
            text=t['en']
        struct.pack_into('<I',data,(j+(i>=1432))*4,len(data))
        data.extend(text.encode('cp932')+b'\0')
    return bytes(data)
def cardrefs():
    refs=collections.defaultdict(list)
    for a in [*range(0x37033c,0x370690,16),*range(0x370690,0x370780,4)]:
        ptr=u(elf,a-DELTA)
        if ptr==0x395490:continue
        assert 0x3954a0<=ptr<0x397730
        refs[ptr].append(a)
    return refs
def cstr(d,a):
    return d[a-DELTA:d.index(b'\0',a-DELTA)]
def archive_ui():
    fields=[(0x36a8a0+64*j,'chapter',64) for j in range(7)]
    for i in range(39):
        a=0x36ac60+172*i
        fields.extend(((a+4,'era',64),(a+72,'event',64)))
    fields.extend((0x36c6a0+64*j,'movie',64) for j in range(33))
    for a in (0x394970,0x394990,0x3949b0):
        fields.append((a,'date' if a==0x394970 else 'link',len(cstr(elf,a))+1))
    yield from fixed_fields(fields)
def equipment_ui():
    fields=[]
    for i in range(70):
        a=0x2b6810+70*i
        fields.extend(((a,'item',20),(a+36,'acquisition',34)))
    fields.extend((0x2b7c70+17*i,'effect',17) for i in range(57))
    yield from fixed_fields(fields)
def training_ui():
    yield from fixed_fields((0x374cc0+48*i,'topic',14) for i in range(18))
    refs=collections.defaultdict(list)
    for p in range(0x375200,0x375200+18*12,4):
        a=u(elf,p-DELTA)
        if not a:continue
        assert 0x398108<=a<=0x398268 and a%8==0
        refs[a].append(p)
    for a,ptrs in refs.items():
        raw=cstr(elf,a)
        yield dict(id=f'E{a:06X}',addr=a,group='drill',refs=ptrs,tokens=[],
                   sig=fingerprint(raw),jp=raw.decode('cp932'),status='pending')
def fixed_fields(fields):
    for a,group,n in fields:
        raw=cstr(elf,a)
        if not raw or elf[a-DELTA:a-DELTA+n]!=raw.ljust(n,b'\0'):raise ValueError((hex(a),group))
        text=raw.decode('cp932')
        yield dict(id=f'E{a:06X}',group=group,addr=a,slot=n,sig=fingerprint(raw),
                   jp=text,refs=[],tokens=TOKEN.findall(text),status='pending')
def ui():
    import archive_extras
    yield from archive_extras.fields()
    import trials
    yield from trials.fields()
    import arts
    yield from arts.fields()
    import summary_ui
    yield from summary_ui.fields()
    import boards
    yield from boards.fields()
    import estate
    yield from estate.fields()
    import speakers
    yield from speakers.fields()
    refs=collections.defaultdict(list)
    yield from archive_ui()
    yield from equipment_ui()
    yield from training_ui()
    from profiles import fields
    yield from fields()
    for addr in (0x393ab0,0x393b00,0x393b20,0x393b70,0x393ba0,0x393bd0,0x393bf0,0x393c20,
                 0x393c50,0x393c80,0x393cf0,0x393d30,0x393d60,0x393d90,0x393dc0,0x393df0,0x393e20,0x393e60):
        raw=cstr(elf,addr)
        yield dict(id=f'E{addr:06X}',group='arts',addr=addr,sig=fingerprint(raw),
                   jp=raw.decode('cp932'),refs=[],tokens=TOKEN.findall(raw.decode('cp932')),status='pending')
    for addr in range(0x36d6b0,0x36d8b0,128):
        raw=cstr(elf,addr)
        yield dict(id=f'E{addr:06X}',group='status',addr=addr,sig=fingerprint(raw),
                   jp=raw.decode('cp932'),refs=[],tokens=TOKEN.findall(raw.decode('cp932')),status='pending')
    for p in range(0x36fb10,0x36fbdc,4):
        a=u(elf,p-DELTA)
        assert 0x394d50<=a<=0x394fd0 and a%8==0
        refs[a].append(p)
    assert len(refs)==42
    for addr in [0x394cf0,0x394d10,0x394d30,*refs]:
        raw=cstr(elf,addr)
        yield dict(id=f'E{addr:06X}',group='legend',addr=addr,sig=fingerprint(raw),
                   jp=raw.decode('cp932'),refs=refs.get(addr,[]),tokens=[],status='pending')
    for addr in range(0x392fa8,0x393018,16):
        raw=cstr(elf,addr)
        yield dict(id=f'E{addr:06X}',group='pause',addr=addr,sig=fingerprint(raw),
                   jp=raw.decode('cp932'),refs=[],tokens=[],status='pending')
    for addr in range(0x357630,0x357830,64):
        raw=cstr(elf,addr)
        yield dict(id=f'E{addr:06X}',group='title',addr=addr,sig=fingerprint(raw),
                   jp=raw.decode('cp932'),refs=[],tokens=[],status='pending')
    for a,b,group in [(0x3954a0,0x397730,'card'),(0x397730,0x397800,'system'),(0x397880,0x3979b0,'system'),
                      (0x397c80,0x3980f0,'settings')]:
        for m in re.finditer(b'[^\0]+',elf[a-DELTA:b-DELTA]):
            addr=a+m.start()
            if addr%16 or len(m[0])<8:continue
            raw=cstr(elf,addr)
            text=raw.decode('cp932')
            yield dict(id=f'E{addr:06X}',group=group,addr=addr,sig=fingerprint(raw),jp=text,
                       refs=cardrefs().get(addr,[]),tokens=TOKEN.findall(text),status='pending')
def candidates(d):
    for m in re.finditer(rb'[^\x00]{2,1000}\x00',d):
        if m.start()%2:continue
        try:t=m[0][:-1].decode('cp932')
        except UnicodeError:continue
        if not re.search('[ぁ-ヿ一-龯０-９Ａ-Ｚｦ-ﾟ]',t) or any(ord(c)<32 and c not in '\n\r\t' for c in t):continue
        yield dict(id=f'E{m.start()+DELTA:06X}',sig=fingerprint(m[0][:-1]),jp=t)
def extract(write):
    totals=collections.Counter()
    for i,cat in GROUPS.items():
        d=unpack(entry(i));rows=list(split(i,d))
        if join(i,rows,{})!=d:raise ValueError(f'{i} round trip')
        stats=collections.Counter(r['status'] if r else 'null' for r in rows)
        totals.update(stats)
        print(i,cat,dict(stats),next(r['id'] for r in rows if r))
        if write:save(source/f'D{i}.json',rows)
    rows=list(ui())
    print(totals,collections.Counter(r['group'] for r in rows),rows[0]['id'],rows[-1]['id'])
    assert set(cardrefs())=={r['addr'] for r in rows if r['group']=='card'}
    cand=list(candidates(elf))
    print(len(cand),'ELF candidates before manual classification')
    if write:
        save(source/'ui.json',rows)
        save(source/'candidates.json',cand)
        save(source/'speakers.json',[dict(id=i,fields=[elf[q+a:q+b].split(b'\0')[0].decode('932') for a,b in [(0,10),(10,20),(20,36),(36,52)]]) for i in range(177) for q in [0x231050+i*58]])
if __name__=='__main__':extract('--write' in sys.argv)
