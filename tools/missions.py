"""D1436 preflight. Read 'slot English text' lines from stdin, retaining each ID."""
import argparse,sys
from functools import lru_cache
from records import EN,load,save,split,join
from disc import hdr,unpack,entry
from archive import repack
from vwf import pixels

def validate(text):
    lines=text.split('\n')
    if not text.isascii() or len(text)>=217 or '%' in text or lines[-1] or not 2<=len(lines)<=10:
        raise ValueError(text)
    for s in lines[:-1]:
        if not s.isprintable() or not s or s!=s.strip() or '  ' in s or len(s)>19 or pixels(s)>190:
            raise ValueError(s)

def layout(s):
    if not s or s!=s.strip() or '  ' in s or not s.isascii() or not s.isprintable():
        raise ValueError(s)
    words=s.split(' ')
    @lru_cache(None)
    def lines(i):
        if i==len(words):return 0,()
        options=[]
        for j in range(i+1,len(words)+1):
            segment=' '.join(words[i:j])
            if len(segment)>19:break
            score,rest=lines(j)
            penalty=(19-len(segment))**2 if rest else (35 if len(segment)<6 else 0)
            if segment.endswith(('.','!','?')):penalty-=35
            if words[j-1].lower() in {'a','the','to','of','an','from','and','your','our','at','by','in','on','for'}:penalty+=40
            options.append((score+1000+penalty,(segment,)+rest))
        if not options:raise ValueError(words[i])
        return min(options)
    result='\n'.join(lines(0)[1])+'\n'
    assert ' '.join(result.splitlines())==s
    return result

def preflight(draft,write=False,show=False):
    raw=unpack(entry(1436))
    rows=list(split(1436,raw))
    active={i:r for i,r in enumerate(rows) if r and r['status']!='empty'}
    en={}
    for line in draft:
        index,txt=line.split(' ',1)
        i=int(index)
        if i in en or i not in active:raise ValueError(i)
        en[i]=txt
    # Identical prompts sometimes have a full-width space or a different line break.
    seen={}
    repeats=[]
    for i,r in active.items():
        source=r['jp'].replace('\n','').strip()
        if source in seen and i not in en and seen[source] in en:
            en[i]=en[seen[source]]
            repeats.append((i,seen[source]))
        seen.setdefault(source,i)
    print('Reviewed',len(en),'of',len(active),'including',len(repeats),'repeats',repeats[:4])
    changes={}
    errors=[]
    for i,txt in sorted(en.items()):
        r=active[i]
        target=layout(txt)
        try:validate(target)
        except ValueError:errors.append((i,len(target.splitlines()),txt))
        if show or i in [0,452,max(en)]:
            print(i,'|'.join(target.splitlines()))
        changes[r['id']]={**r,'en':target,'status':'reviewed'}
    if errors:raise ValueError(errors)
    if len(changes)!=len(active):
        print('Pending',sorted(set(active)-set(en))[:6])
        if write:raise ValueError('Incomplete table')
        return
    data=join(1436,rows,changes)
    unpacked=list(split(1436,data))
    for i,r in enumerate(unpacked):
        assert r['jp']==(changes[r['id']]['en'] if i in active else rows[i]['jp'])
    packed=repack(1436,data)
    print('bytes',len(raw),'->',len(data),'stored',len(packed),'of',hdr(1436)[2]*2048)
    path=EN/'D1436.json'
    battle=EN/'battle.json'
    edits=load(battle)
    other=[r for r in edits if r['id']!='D1436.000']
    if len(other)!=len(edits):
        original=next(r for r in edits if r['id']=='D1436.000')
        print('Moving D1436.000 from battle.json, previously',repr(original['en']))
        assert original['sig']==changes['D1436.000']['sig']
    result=list(changes.values())
    if path.exists() and load(path)!=result:raise ValueError('Review prior work first')
    if write:
        save(path,result)
        if edits!=other:save(battle,other)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--write',action='store_true')
    p.add_argument('--show',action='store_true')
    args=p.parse_args()
    preflight(sys.stdin.read().splitlines(),args.write,args.show)
