"""Read-only secondary scan of non-picture areas for Japanese outside known script tables."""
import collections,re
from records import GROUPS,load,source

def audit():
    pics=load(source/'pictures.json')
    exclude=collections.defaultdict(list)
    for r in pics:
        i=int(r['id'][1:].split('.')[0])
        exclude[i].append((r['offset'],r['bytes']+r['clut_bytes']))
    found=collections.Counter()
    seen=set()
    for i in (1,2,*range(461,1816)):
        if i in GROUPS or i in (1166,1167,1439):continue
        d=bytearray((source/f'{i:04}.bin').read_bytes())
        for p,n in exclude[i]:
            if not 0<=p<p+n<=len(d):raise ValueError((i,p,n))
            d[p:p+n]=bytes(n)
        for m in re.finditer(rb'(?:[\x81-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc]){4,}',d):
            try:t=m[0].decode('cp932')
            except UnicodeDecodeError:continue
            if len(set(t))<4 or not re.search('[ぁ-ゖァ-ヺ]',t) or not re.search('[一-龯ぁ-ゖァ-ヺ]{4,}',t):continue
            found[i]+=1
            if t not in seen:print(i,hex(m.start()),t)
            seen.add(t)
    print(len(found),'members,',sum(found.values()),'hits,',len(seen),'distinct byte strings')

if __name__=='__main__':audit()
