"""Spoken messages selected by EE 0x1c0950. Input is 'game_number English'."""
import argparse,struct,sys
from records import save,load,EN,elf,cstr,DELTA,u,TOKEN
from inspect_game import messages,POOL
import training
from training import FIRST,START,LIMIT
from vwf import pixels

def fits(line):
    return (line and line.isascii() and line.isprintable() and 0<len(line)<=48
            and line.strip()==line and '%' not in line and '  ' not in line
            and pixels(line)<=432)

def wrap(s):
    if fits(s) and pixels(s)<=317:return s
    options=[]
    for j,c in enumerate(s):
        if c!=' ':continue
        a,b=s[:j],s[j+1:]
        if not fits(a) or not fits(b):continue
        x,y=pixels(a),pixels(b)
        cost=abs(x-y)+max(0,max(x,y)-320)*2
        if a.endswith(('!','?','.')):cost-=106
        elif a.endswith(','):cost-=55
        if a.split()[-1].lower() in ('a','the','my','your','an','to','of','in','on','for','and','but','with','that','if','we','i','this','those','at'):cost+=135
        if a.split()[-1].lower() in ('you','there','get','give','can','are','would','was','have','is','will','did','has','as'):cost+=60
        if a.endswith(('take it','have it','would do','duty to','my big')):cost+=100
        if b.startswith('...'):cost+=12
        options.append((cost,a+'\n'+b))
    if options:return min(options)[1]
    if fits(s):return s
    raise ValueError(s)

def source_rows():
    return [r for r in messages(elf) if r['ptr']<FIRST]

def diagnostic(r):
    # Keep the exact game number. The 51 bare ASCII numbers have no prose.
    n=str(r['number'])
    if r['jp']==n:return n.encode()
    if r['jp']!=''.join(chr(ord(c)+0xfee0) for c in n)+'です。':raise ValueError(r['id'])
    return ('No.'+n).encode()

def lesson_end(game):
    end=START
    for p in range(FIRST,training.END,4):
        a=u(game,p-DELTA)
        if not START<=a<LIMIT or a%4:raise ValueError(('Lesson pointer',hex(p)))
        end=max(end,a+((len(cstr(game,a))+4)&~3))
    if end>LIMIT:raise ValueError('Lesson pool bounds')
    return end

def insert(game,changes):
    rows=source_rows()
    needed={r['id'] for r in rows if r['status']=='pending'}
    if needed-set(changes):raise ValueError(('Incomplete messages',sorted(needed-set(changes))[:3]))
    # Validate every original byte including the alignment padding, and keep
    # the same pointer tables. Use the free tail after the rebuilt lessons.
    tail=lesson_end(game)
    if any(game[tail-DELTA:LIMIT-DELTA]):raise ValueError('Unknown data after lessons')
    original=bytearray(START-POOL)
    for r in rows:
        a=r['address']
        raw=cstr(elf,a)
        if not POOL<=a<START-len(raw):raise ValueError(r['id'])
        original[a-POOL:a-POOL+len(raw)]=raw
    if game[POOL-DELTA:START-DELTA]!=original:raise ValueError('Unknown data in field text area')
    game[POOL-DELTA:START-DELTA]=bytes(len(original))
    placed={}
    result={}
    pos=POOL
    for r in sorted(rows,key=lambda r:r['address']):
        key=r['id']
        t=changes.get(key)
        if t:
            lines=t['en'].split('\n')
            if (r['status']!='pending' or t['sig']!=r['sig'] or r['tokens']!=TOKEN.findall(t['en'])
                    or len(lines)>2 or not all(map(fits,lines))):raise ValueError(t)
            raw=t['en'].encode('ascii')
        else:raw=diagnostic(r)
        # Only share storage when the complete encoded lines are identical.
        if raw not in placed:
            if pos<START and pos+len(raw)>=START or pos==START:pos=tail
            if pos+len(raw)>=LIMIT:raise ValueError(('Field text full',key))
            game[pos-DELTA:pos-DELTA+len(raw)]=raw
            placed[raw]=pos
            pos+=(len(raw)+4)&~3
        a=placed[raw]
        struct.pack_into('<I',game,r['ptr']-DELTA,a)
        if t:result[key]=dict(address=a,width=max(map(pixels,lines)),refs=[r['ptr']],number=r['number'])
    if set(result)!=set(changes):raise ValueError(set(result)^set(changes))
    print('Field text',len(result),'reviewed',len(placed),'strings',
          max(0,pos-tail),'of',LIMIT-tail,'bytes used after lessons')
    return result

def verify(game,changes):
    tail=lesson_end(game)
    for r in source_rows():
        key=r['id']
        a=u(game,r['ptr']-DELTA)
        expected=changes[key]['en'].encode() if key in changes else diagnostic(r)
        if not (POOL<=a<START-len(expected) or tail<=a<LIMIT-len(expected)) or a%4:raise ValueError((key,a))
        if cstr(game,a)!=expected:raise ValueError(key)
    if game[training.END-DELTA:0x343de0-DELTA]!=elf[training.END-DELTA:0x343de0-DELTA]:raise ValueError('Range table')
    for p in range(0x33ea10,FIRST,4):
        if not u(elf,p-DELTA) and u(game,p-DELTA):raise ValueError(('Filled empty pointer',hex(p)))

def prepare(lines,group,show=False,write=False):
    from build import translations
    rows={r['number']:r for r in source_rows() if r['status']=='pending'}
    changes={}
    errors=[]
    for line in lines:
        num,s=line.split(' ',1)
        n=int(num)
        r=rows[n]
        if (n<1000)!=(group=='town') or n in changes or 1200<=n<1204:raise ValueError(n)
        try:en=wrap(s)
        except ValueError:
            errors.append((n,s))
            continue
        if show or not changes:print(n,r['id'],en.replace('\n','|'))
        changes[n]={**r,'en':en,'status':'reviewed'}
        if 501<=n<=573:changes[n]['speaker']=n-500
    if errors:
        for n,s in errors:print('Check',n,s)
        raise ValueError(len(errors))
    if set(changes)!={n for n in rows if (n<1000)==(group=='town') and not 1200<=n<1204}:raise ValueError('Incomplete lines')
    tr=translations()
    packed={k:r for k,r in tr.items() if k.startswith('M') and int(k[1:],16)<FIRST}
    packed.update({r['id']:r for r in changes.values()})
    game=bytearray(elf)
    training.insert(game,{k:r for k,r in tr.items() if k.startswith('M') and FIRST<=int(k[1:],16)<training.END})
    if len(packed)==len(rows):
        insert(game,packed)
        verify(game,packed)
    else:print('Preview of one group. Full placement requires both field groups.')
    widths=sorted((max(map(pixels,r['en'].split('\n'))),n) for n,r in changes.items())
    print(len(changes),group,'widest',widths[-6:])
    if write:
        path=EN/f'M_{group}.json'
        if path.exists():
            for r in load(path):
                if changes.get(r['number'])!=r:raise ValueError(('Review prior work',r['number']))
        save(path,list(changes.values()))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('group',choices=['town','combat'])
    p.add_argument('--write',action='store_true')
    p.add_argument('--show',action='store_true')
    args=p.parse_args()
    prepare(sys.stdin.read().splitlines(),**vars(args))
