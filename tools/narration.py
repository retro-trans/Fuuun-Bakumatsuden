"""Check and lay out the 51 two-part Legends scrolls from D1438."""
import argparse,sys,textwrap
from functools import lru_cache
from records import EN,load,save,split,join
from disc import unpack,entry,hdr
from archive import repack

def validate(text):
    lines=text.splitlines()
    if not (text.isascii() and text.endswith('\n') and 1<=len(lines)<=16 and '%' not in text):
        raise ValueError(text)
    for s in lines:
        if not s or not s.isprintable() or s.strip()!=s or len(s)>40 or '  ' in s:
            raise ValueError(s)
    if text!=''.join(s+'\n' for s in lines):raise ValueError(text)

def first_page(s):
    # Page two begins on row 17 even when page one has fewer lines.
    words=s.split(' ')
    target=(len(s)-15)/16
    @lru_cache(None)
    def find(i,n):
        if not n:return (0,()) if i==len(words) else (float('inf'),())
        best=(float('inf'),())
        for j in range(i+1,len(words)-n+2):
            t=' '.join(words[i:j])
            if len(t)>40:break
            value,rest=find(j,n-1)
            value+=(len(t)-target)**2
            if t.endswith(('.','?','!')):value-=10
            if words[j-1].lower() in {'a','the','of','an','to','for','in','on','at'}:value+=14
            if value<best[0]:best=(value,(t,)+rest)
        return best
    return list(find(0,16)[1])

def layout(s,continued=False):
    # The native 22px face advances half a cell per ASCII byte, including spaces.
    if not s.isascii() or not s.isprintable() or '  ' in s or s!=s.strip():raise ValueError(s)
    lines=first_page(s) if continued else textwrap.wrap(s,40,break_long_words=False,break_on_hyphens=False)
    if ' '.join(lines)!=s:raise ValueError(s)
    # Avoid a very short final line, without adding another timed line.
    if len(lines)>1 and len(lines[-1])<13:
        while len(lines[-1])<13 and ' ' in lines[-2]:
            left,word=lines[-2].rsplit(' ',1)
            if len(left)<18 or len(word)+1+len(lines[-1])>36:break
            lines[-2:]=[left,word+' '+lines[-1]]
    return '\n'.join(lines)+'\n'

def preflight(draft,write=False,show=False):
    raw=unpack(entry(1438))
    rows=list(split(1438,raw))
    changes={}
    bad=[]
    for line in draft:
        number,s=line.split(' ',1)
        i=int(number)
        if i<0 or i>=len(rows):raise ValueError(i)
        r=rows[i]
        if not r['jp'] or r['id'] in changes:raise ValueError(i)
        text=layout(s,i%2==0 and bool(rows[i+1]['jp']))
        try:validate(text)
        except ValueError:bad.append((i,len(text.splitlines()),len(text),text.splitlines()[16:]))
        if show:print(i,text.replace('\n','|'))
        changes[r['id']]={**r,'en':text,'status':'reviewed'}
    pending=[i for i,r in enumerate(rows) if r['jp'] and r['id'] not in changes]
    data=join(1438,rows,changes)
    print(len(changes),'reviewed. Pending',len(pending),pending[:3], 'bytes',len(raw),'->',len(data),'invalid',bad)
    if changes:
        for r in [next(iter(changes.values())),list(changes.values())[-1]]:print(r['id'],r['en'][:76].replace('\n','|'))
    if pending or bad:
        if write:raise ValueError('Incomplete or invalid pages')
        return
    for r,t in zip(rows,split(1438,data),strict=True):
        assert t['jp']==(changes[r['id']]['en'] if r['jp'] else '')
    packed=repack(1438,data)
    print('Stored',len(packed),'of',hdr(1438)[2]*2048)
    result=[changes[r['id']] for r in rows if r['jp']]
    path=EN/'D1438.json'
    if path.exists() and load(path)!=result:
        changed=[]
        for old,new in zip(load(path),result,strict=True):
            if old==new:continue
            if (old['en'].split()!=new['en'].split() or {**old,'en':new['en']}!=new):
                raise ValueError('Review existing translation first')
            changed.append(new['id'])
        print('Reflow only',len(changed),changed[:3])
    if write:save(path,result)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--show',action='store_true')
    p.add_argument('--write',action='store_true')
    args=p.parse_args()
    preflight(sys.stdin.read().splitlines(),args.write,args.show)
