"""Archive history, 39 events with three text layers of eight lines each."""
from functools import lru_cache
import argparse, sys
from records import join,split,save,load,EN,DELTA
from disc import elf,u,unpack,entry,hdr
from archive import repack
from vwf import pixels

def validate_label(row,text):
    group=row['group']
    limit={'date':(22,198),'link':(30,269),'event':(22,194),
           'chapter':(6,54),'era':(6,54),'movie':(40,360)}[group]
    if not text or len(text)+1>row['slot'] or not text.rstrip('\n').isprintable():raise ValueError(row['id'])
    sample=text
    if group=='date':
        sample=text % (1867,'Keio 3',12)
    elif group=='link':
        if not text.startswith('%%c1') or not text.endswith('%%c0\n'):raise ValueError(row['id'])
        sample=text % 'Intro'
        if len(sample)+1>=32:raise ValueError(row['id'])
    elif '%' in text:raise ValueError(row['id'])
    if len(sample)>limit[0] or pixels(sample)>limit[1]:raise ValueError((row['id'],sample,limit))

def branches(event):
    off=0x36ac60+172*event+136-DELTA
    return tuple(u(elf,off+i) for i in (0,4))

def validate(text,more,tags):
    lines=text.splitlines()
    if not text.endswith('\n') or len(lines)>8 or (more and len(lines)!=8):
        raise ValueError(('layer',text))
    if not more and len(lines)<8 and len(lines)+tags>8:raise ValueError(('chapter',text))
    if not text.isascii() or '%' in text or text!=''.join(s+'\n' for s in lines):raise ValueError(text)
    for line in lines:
        if not line or line.strip()!=line or '  ' in line or not line.isprintable() or len(line)>51 or pixels(line)>461:
            raise ValueError(line)
    if len(text)+tags*32>=512:raise ValueError(text)

def layout(s,more,tags):
    words=s.split()
    if not s or ' '.join(words)!=s:raise ValueError(s)
    @lru_cache(None)
    def fit(i,n):
        if n==0:return (0,()) if i==len(words) else (float('inf'),())
        best=(float('inf'),())
        for j in range(i+1,min(len(words)-n+2,i+40)):
            line=' '.join(words[i:j])
            if len(line)>51 or pixels(line)>461:break
            cost,tail=fit(j,n-1)
            cost+=(51-len(line))**2*(0.2 if n==1 and not more else 1)
            if line.endswith(('.',',','!','?')):cost-=23
            if words[j-1].lower() in ('a','the','in','on','at','an','of','and','to'):cost+=35
            if cost<best[0]:best=(cost,(line,)+tail)
        return best
    for n in range(8 if more else 1,9):
        if n<8 and n+tags>8:continue
        lines=fit(0,n)[1]
        if lines:
            assert ' '.join(lines)==s
            value='\n'.join(lines)+'\n'
            validate(value,more,tags)
            return value
    raise ValueError('too long')

def check(group,rows):
    assert len(rows)==117
    if {r['id'] for r in rows if r['jp']}!=set(group):raise ValueError('Incomplete history')
    for i,r in enumerate(rows):
        if not r['jp']:continue
        more=i%3<2 and bool(rows[i+1]['jp'])
        validate(group[r['id']]['en'],more,sum(bool(x) for x in branches(i//3)))

def prepare(draft,write=False,show=False):
    raw=unpack(entry(1433))
    rows=list(split(1433,raw))
    group={}
    for line in draft:
        index,s=line.split(' ',1)
        i=int(index)
        r=rows[i]
        if i<0 or not r['jp'] or r['id'] in group:raise ValueError(index)
        more=i%3<2 and bool(rows[i+1]['jp'])
        try:value=layout(s,more,sum(bool(x) for x in branches(i//3)))
        except ValueError as e:
            print(i,len(s),e)
            continue
        if show:print(i,value.replace('\n','|'))
        group[r['id']]={**r,'en':value,'status':'reviewed'}
    missing=[i for i,r in enumerate(rows) if r['jp'] and r['id'] not in group]
    data=join(1433,rows,group)
    print('History',len(group),'missing',len(missing),missing[:10],'expanded',len(raw),'->',len(data))
    if group:
        for v in [next(iter(group.values())),list(group.values())[-1]]:print(v['id'],v['en'][:90].replace('\n','|'))
    if missing:
        if write:raise ValueError('Unfinished')
        return
    check(group,rows)
    for row,r in zip(rows,split(1433,data),strict=True):
        assert r['jp']==(group[row['id']]['en'] if row['jp'] else '')
    print('Stored',len(repack(1433,data)),'capacity',hdr(1433)[2]*2048)
    if len(data)>len(raw):raise ValueError('Check history allocation')
    result=[group[r['id']] for r in rows if r['jp']]
    path=EN/'D1433.json'
    if write:
        if path.exists() and load(path)!=result:raise ValueError('Review existing translations')
        save(path,result)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--show',action='store_true')
    p.add_argument('--write',action='store_true')
    args=p.parse_args()
    prepare(sys.stdin.read().strip().splitlines(),args.write,args.show)
