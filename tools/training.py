"""Prepare the dojo manual, practice prompts and training art."""
import argparse,re,sys,struct
from records import split,join,EN,save,load,TOKEN,fingerprint,cstr,DELTA
from disc import unpack,entry,hdr,elf,u
from archive import repack
from vwf import pixels

FIRST=0x343830
END=0x343b34
START=0x38f620
LIMIT=0x392e30

def lesson_rows():
    for p in range(FIRST,END,4):
        addr=u(elf,p-DELTA)
        if not START<=addr<LIMIT:raise ValueError(hex(p))
        raw=cstr(elf,addr)
        text=raw.decode('cp932')
        yield dict(id=f'M{p:06X}',ptr=p,address=addr,sig=fingerprint(raw),
                   jp=text,tokens=TOKEN.findall(text),speaker='Katsu Kaishu')

def fits(line):
    v=visible(line)
    return (0<len(v)<=48 and line.isascii() and v.isprintable() and '%' not in v
            and v.strip()==v and pixels(v)<=432 and len(line)<=78
            and line.count('%%c1')==line.count('%%c0'))

def dialogue(s):
    s=encode(s)
    if fits(s):return s
    choices=[]
    for i,c in enumerate(s):
        if c!=' ':continue
        a,b=s[:i],s[i+1:]
        if fits(a) and fits(b):
            cost=abs(pixels(visible(a))-pixels(visible(b)))
            if a.endswith(('.',',','?','!')):cost-=115
            if a.split()[-1].lower() in ('a','an','the','of','from','your','to','in','with','and'):cost+=60
            choices.append((cost,a+'\n'+b))
    if not choices:raise ValueError(s)
    return min(choices)[1]

def insert(game,changes):
    rows=list(lesson_rows())
    if set(changes)!={r['id'] for r in rows}:raise ValueError('Incomplete lessons')
    # Only the final, fully classified portion of the message table moves.
    original=bytearray(LIMIT-START)
    for r in rows:
        off=r['address']-START
        raw=cstr(elf,r['address'])
        original[off:off+len(raw)]=raw
    if original!=game[START-DELTA:LIMIT-DELTA]:raise ValueError('Unexpected lesson data')
    game[START-DELTA:LIMIT-DELTA]=bytes(len(original))
    pos=START
    placed={}
    loc={}
    for r in rows:
        t=changes[r['id']]
        text=t['en']
        lines=text.split('\n')
        if (t['sig']!=r['sig'] or TOKEN.findall(text)!=r['tokens'] or len(lines)>2
                or not all(map(fits,lines)) or len(text)>=128):
            raise ValueError(t)
        key=(r['address'],text)
        if key not in placed:
            raw=text.encode()+b'\0'
            if pos+len(raw)>LIMIT:raise ValueError('Training script exceeds pool')
            game[pos-DELTA:pos-DELTA+len(raw)]=raw
            placed[key]=pos
            pos+=(len(raw)+3)&~3
        addr=placed[key]
        struct.pack_into('<I',game,r['ptr']-DELTA,addr)
        loc[t['id']]=dict(address=addr,width=max(pixels(visible(s)) for s in lines),refs=[r['ptr']])
    return loc

def lessons(lines,write,show):
    changes={}
    for i,(r,line) in enumerate(zip(lesson_rows(),lines,strict=True)):
        try:txt=dialogue(line)
        except ValueError as e:
            print(i,'check',e)
            continue
        if show:print(i,visible(txt).replace('\n','|'))
        changes[r['id']]={**r,'en':txt,'status':'reviewed'}
    loc=insert(bytearray(elf),changes)
    print(len(loc),'lines, final string at',hex(max(x['address'] for x in loc.values())))
    print(changes['M343838']['en'])
    if write:export('lessons',list(changes.values()))

def validate_label(row,text):
    if not text or text.strip()!=text or not text.isascii() or not text.isprintable() or '%' in text:
        raise ValueError(row)
    if row['group']=='topic':
        if len(text)>11:raise ValueError(text)
    elif len(text)>13 or pixels(text)>112:raise ValueError(text)

def visible(s):
    return re.sub('%%c[0-3]','',s)

def validate(s):
    if not s.endswith('\n') or s.count('\n')!=11 or not s.isascii() or not s.strip():
        raise ValueError(s)
    for line in s.split('\n'):
        v=visible(line)
        if len(v)>25 or '%' in v or not v.isprintable() or v.strip()!=v or len(line)>78:
            raise ValueError(line)
        if line.count('%%c0')*2!=line.count('%%c'):raise ValueError(line)
    if len(s)>510:raise ValueError(s)

def check(group,rows):
    if len(rows)!=144 or set(group)!={r['id'] for r in rows if r['jp']}:raise ValueError('Incomplete manual')
    for r in rows:
        if not r['jp']:continue
        s=group[r['id']]['en']
        validate(s)
        if TOKEN.findall(s)!=r['tokens']:raise ValueError(r['id'])

def encode(s):
    if any(c in s for c in '%~'):raise ValueError(s)
    for a,b,n in [('(',')',1),('[',']',2),('{','}',3)]:
        s=s.replace(a,'%%c'+str(n)).replace(b,'%%c0')
    return s

def layout(s):
    out=[]
    for para in s.split('|'):
        line=''
        for word in re.findall(r'(?:\([^)]*\)|\[[^\]]*\]|\{[^}]*\}|[^\s({\[]+)+',para):
            word=encode(word)
            if line and len(visible(line+' '+word))>25:
                out.append(line)
                line=''
            line=(line+' '+word).lstrip()
        out.append(line)
    s2='\n'.join(out)+'\n'*max(1,12-len(out))
    if ' '.join(s2.split())!=' '.join(encode(s.replace('|',' ')).split()):raise ValueError(s)
    validate(s2)
    return s2

def prepare(lines,write,show):
    raw=unpack(entry(1435))
    rows=list(split(1435,raw))
    cards={}
    for line in lines:
        j,s=line.split(' ',1)
        r=rows[int(j)]
        if r['id'] in cards or not r['jp']:raise ValueError(j)
        try:txt=layout(s)
        except ValueError as exc:
            print(j,'check',repr(str(exc)))
            continue
        if TOKEN.findall(txt)!=r['tokens']:
            print(j,'color sequence mismatch',TOKEN.findall(txt),r['tokens'])
            continue
        if show:print(j,visible(txt).rstrip().replace('\n','|'))
        cards[r['id']]={**r,'en':txt,'status':'reviewed'}
    check(cards,rows)
    new=join(1435,rows,cards)
    print(len(cards),'manual pages',len(raw),'->',len(new),'capacity',0x2800)
    print(cards['D1435.000']['en'].strip())
    if len(new)>0x2800:raise ValueError('Training heap')
    print('Compressed',len(repack(1435,new)),hdr(1435)[2]*2048)
    if write:export('D1435',list(cards.values()))

def export(name,rows):
    path=EN/(name+'.json')
    if path.exists() and load(path)!=rows:raise ValueError('Review '+name)
    save(path,rows)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--write',action='store_true')
    p.add_argument('--show',action='store_true')
    p.add_argument('--lessons',action='store_true')
    opt=p.parse_args()
    (lessons if opt.lessons else prepare)(sys.stdin.read().strip().splitlines(),opt.write,opt.show)
