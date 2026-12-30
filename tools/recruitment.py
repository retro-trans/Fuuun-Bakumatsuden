"""Recruitment replies in disc order. Use | for the line break."""
import sys,argparse
from records import EN,load,save,elf,DELTA,join,split
from disc import entry,unpack,hdr,u
from archive import repack

def speakers():
    base=0x33dd80-DELTA
    ids=[u(elf,base+4*i) for i in range(62)]
    if len(set(ids))!=62 or max(ids)>71 or u(elf,base+248)!=0xffffffff:
        raise ValueError('Recruitment speaker IDs')
    return ids

def validate(text):
    parts=text.split('\n')
    if len(parts)!=2 or not parts[0] or '%' in text or not text.isascii():
        raise ValueError(text)
    if any(len(s)>32 or not s.isprintable() or '  ' in s or s.strip()!=s for s in parts):
        raise ValueError(text)

def check(group,rows):
    if len(rows)!=4*len(speakers()) or set(group)!={r['id'] for r in rows}:
        raise ValueError('Missing recruitment reply')
    for r in rows:
        validate(group[r['id']]['en'])

def main(lines,show=False,write=False):
    raw=unpack(entry(1437))
    rows=list(split(1437,raw))
    ids=speakers()
    result={}
    for i,(r,s) in enumerate(zip(rows,lines,strict=True)):
        text=s.replace('|','\n') if '|' in s else s+'\n'
        if show or i in (0,112,247):print(i,ids[i//4],s)
        result[r['id']]={**r,'speaker':ids[i//4],'variant':i%4,'status':'reviewed','en':text}
    check(result,rows)
    data=join(1437,rows,result)
    for r in split(1437,data):
        if r['jp']!=result[r['id']]['en']:raise ValueError(r['id'])
    packed=repack(1437,data)
    print(len(result),'replies',len(raw),'->',len(data),'stored',len(packed),'of',hdr(1437)[2]*2048)
    if len(data)>0x2800:raise ValueError('Ally screen allocation')
    if write:
        path=EN/'D1437.json'
        if path.exists() and load(path)!=list(result.values()):raise ValueError('Review existing work')
        save(path,list(result.values()))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--show',action='store_true')
    p.add_argument('--write',action='store_true')
    main(sys.stdin.read().splitlines(),**vars(p.parse_args()))
