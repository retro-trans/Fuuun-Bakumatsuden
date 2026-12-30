"""Check the Status inventory fields and lay out the D1432 information cards."""
from records import split,join,equipment_ui,EN,load,save
from disc import hdr,entry,unpack
from archive import repack
from vwf import pixels
import sys,argparse,textwrap

# D1432 has a sector-rounded allocation of 0x3800 in the Chapter 1 Estate.
CAPACITY=0x3800
LIMITS={'item':(18,158),'acquisition':(33,295),'effect':(16,141)}

def validate_label(row,s):
    n,w=LIMITS[row['group']]
    if not s or not s.isascii() or not s.isprintable() or '%' in s or s!=s.strip() or len(s)>=row['slot'] or len(s)>n or pixels(s)>w:
        raise ValueError((row['id'],s,len(s),pixels(s)))

def validate(s):
    if not s.endswith('\n') or not s.isascii() or '%' in s or not 1<=s.count('\n')<=11:raise ValueError(s)
    for line in s.splitlines():
        if not line or line.strip()!=line or not line.isprintable() or len(line)>36 or pixels(line)>322:
            raise ValueError(line)
    if s!=''.join(x+'\n' for x in s.splitlines()):raise ValueError(s)

def check(group,rows):
    if len(rows)!=71 or rows[70]['jp'] or set(group)!={r['id'] for r in rows[:70]}:
        raise ValueError('Incomplete equipment cards')
    for r in group.values():validate(r['en'])

def prepare(lines,write=False,show=False):
    data=unpack(entry(1432))
    rows=list(split(1432,data))
    labels=list(equipment_ui())
    cards=[]
    fields=[]
    if len(lines)!=127:raise ValueError(len(lines))
    for i,line in enumerate(lines):
        if i<70:
            name,hint,body=line.split('|')
            fields.extend((name,hint))
            prose,sep,length=body.partition(' Blade ')
            wrapped=textwrap.wrap(prose,36,break_long_words=False,break_on_hyphens=False)
            if sep:wrapped.append('Blade '+length)
            if ' '.join(wrapped)!=body:raise ValueError(i)
            value='\n'.join(wrapped)+'\n'
            cards.append({**rows[i],'en':value,'status':'reviewed'})
            if show:print(i,name,hint,'|'.join(wrapped))
        else:fields.append(line)
    edits=[]
    valid=True
    for r,s in zip(labels,fields,strict=True):
        try:validate_label(r,s)
        except ValueError as err:
            print(err)
            valid=False
        edits.append({**r,'en':s,'status':'reviewed'})
    group={r['id']:r for r in cards}
    check(group,rows)
    rebuilt=join(1432,rows,group)
    print('Equipment',len(edits),len(cards),len(data),'->',len(rebuilt),'limit',CAPACITY)
    print(cards[0]['en'],edits[-1]['en'])
    print('Stored',len(repack(1432,rebuilt)),'capacity',hdr(1432)[2]*2048)
    if not valid or len(rebuilt)>CAPACITY:raise ValueError('Fit')
    if write:
        for path,result in [(EN/'D1432.json',cards),(EN/'equipment.json',edits)]:
            if path.exists() and load(path)!=result:raise ValueError('Review existing translations')
            save(path,result)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--write',action='store_true')
    p.add_argument('--show',action='store_true')
    args=p.parse_args()
    prepare(sys.stdin.read().strip().splitlines(),args.write,args.show)
