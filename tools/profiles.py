"""Archive profile pages. One numbered line per nonempty D1434 record."""
import argparse,sys,struct
from functools import lru_cache
from records import ROOT,EN,load,save,split,join,fingerprint,DELTA,elf,cstr
from disc import entry,unpack,hdr,u
from archive import repack
from vwf import pixels
from tim2 import pictures

TEAMS=('Unknown|Satsuma|Choshu|Tosa|Higo|Mito|Settsu|Matsushiro|Kokura|Echigo|Kaientai|'
       'Kiheitai|Shogunate|Ex-shogunate|Imperial Govt.|Roshigumi|Mibu Roshigumi|Shinsengumi|'
       'Tomb Guard|Mimawarigumi|Genbukan|Ko-Chiba Dojo|Nakanishi Dojo|Renpeikan|Shigakukan|'
       'Hikone|Aizu|Kishu|Totsukawa|Onogawa Stable').split('|')
STYLES='Tennen Rishin|Hokushin Itto|Ono Itto|Shindo Munen|Jigen|Yagyu Shinkage|Other|Hozoin Spear|Bayonet Arts'.split('|')

def palettes(data):
    # The smaller font uses different palette indices for fill and shadow.
    original=unpack(entry(983))
    pics=list(pictures(original))
    d=bytearray(data)
    for j in (18,19,31,32,36,37,38):
        _,w,h,t,o,n,pal,c=pics[j]
        assert t==4 and pal==64 and c==3
        pos=o+n
        src=original[pos:pos+64]
        d[pos:pos+64]=(bytes(16)+src[:16]+bytes(16)+src[16:32] if j<20
                       else src[:4]+bytes(12)+src[:16]+src[32:])
    return bytes(d)

SHORT={16:(0x3974dc,'Mibu Corps'),21:(0x3974ec,'Ko-Chiba'),22:(0x3975e0,'Nakanishi'),29:(0x3975f0,'Onogawa')}
WIDTH=56
BASE=0x36783c
def meta(i):
    a=BASE+i*108
    n=u(elf,a-DELTA)
    p=0x231050+n*58 if n<177 else 0x333d30-DELTA+(n-250)*58
    who=''.join(elf[p+k:p+k+10].split(b'\0')[0].decode('cp932') for k in [0,10])
    team=u(elf,a+68-DELTA)
    style=struct.unpack_from('<h',elf,p+56)[0]
    assert 0<=team<30 and -1<=style<9
    return a,n,who,team,style

def fields():
    # Each 64-byte date field holds at most nine printable bytes plus NUL.
    for i in range(114):
        a,n,who,t,s=meta(i)
        assert len(cstr(elf,a+4))<=9 and not any(elf[a+14-DELTA:a+68-DELTA])
        def field(offset,size,group,jp):
            addr=a+offset
            return dict(id=f'E{addr:06X}',addr=addr,group='profile_'+group,slot=size,jp=jp,
                        sig=fingerprint(jp.encode('cp932')),refs=[],tokens=[],status='pending')
        if n not in (1,2):yield field(14,22,'name',who)
        yield field(36,15,'team',cstr(elf,0x334340+12*t).decode('cp932'))
        if s!=-1:yield field(51,17,'style',cstr(elf,u(elf,0x3342e0+4*s-DELTA)).decode('cp932'))
    for t,(addr,_) in SHORT.items():
        jp=cstr(elf,0x334340+12*t).decode('cp932')
        yield dict(id=f'E{addr:06X}',addr=addr,group='profile_short',slot=16,jp=jp,
                   sig=fingerprint(jp.encode('cp932')),refs=[],tokens=[],status='pending')

def labels(write):
    names={r['jp']:r['en'] for r in load(ROOT/'work/glossary/terms.json')['names']}
    changes=[]
    for r in fields():
        if r['group']=='profile_short':
            en=next(txt for addr,txt in SHORT.values() if addr==r['addr'])
        else:
            i=(r['addr']-BASE)//108
            a,n,who,t,s=meta(i)
            en=dict(profile_name=names[who],profile_team=TEAMS[t],profile_style=STYLES[s])[r['group']]
        if not en.isascii() or len(en)>=r['slot']:raise ValueError((r,en))
        changes.append({**r,'en':en,'status':'reviewed'})
    print(len(changes),'labels',changes[0],max(pixels(r['en']) for r in changes))
    if write:save(EN/'profile_labels.json',changes)

def wrap(text,continued):
    if not text or not text.isascii() or not text.isprintable() or text!=text.strip() or '  ' in text or any(c in text for c in '%\\'):
        raise ValueError(text)
    words=text.split()
    @lru_cache(None)
    def pack(i,n):
        if n==0:return (0,()) if i==len(words) else None
        options=[]
        for j in range(i+1,len(words)+1):
            line=' '.join(words[i:j])
            if len(line)>WIDTH:break
            if pixels(line)>503:continue
            rest=pack(j,n-1)
            if rest is None:continue
            score,lines=rest
            cost=(WIDTH-len(line))**2
            if j<len(words):
                if line.endswith(('.',',','!','?')):cost-=45
                if words[j-1].lower() in {'the','to','a','an','of','in','for','at','and','as','with','by'}:cost+=55
            options.append((score+cost,(line,)+lines))
        return min(options) if options else None
    for n in (range(4,5) if continued else range(1,5)):
        result=pack(0,n)
        if result:return '\n'.join(result[1])+'\n\\0'
    raise ValueError(text)

def check(group,rows,partial=False):
    active={j:r for j,r in enumerate(rows) if r['status']!='empty'}
    if not partial and {r['id'] for r in active.values()}!=set(group):raise ValueError('Incomplete profiles')
    for j,r in active.items():
        key=r['id']
        if key not in group:continue
        text=group[key]['en']
        if not text.endswith('\n\\0') or wrap(text[:-3].replace('\n',' '),j%8!=7 and j+1 in active)!=text:
            raise ValueError(key)

def compile_rows(lines,show=False):
    rows=list(split(1434,unpack(entry(1434))))
    changes={}
    errors=[]
    for line in lines:
        number,s=line.split(' ',1)
        j=int(number)
        r=rows[j]
        if j<0 or r['status']=='empty' or r['id'] in changes:raise ValueError(j)
        try:en=wrap(s,j%8!=7 and rows[j+1]['status']!='empty')
        except ValueError:
            errors.append((j,len(s),s))
            continue
        if show or not changes:print(j,en.replace('\n','|'))
        changes[r['id']]={**r,'subject':meta(j//8)[1],'en':en,'status':'reviewed'}
    for e in errors:print('Check',*e)
    if errors:raise ValueError(len(errors))
    check(changes,rows,partial=True)
    return rows,changes
def main(lines,write=False,show=False):
    rows,changes=compile_rows(lines,show)
    check(changes,rows,partial=not write)
    data=join(1434,rows,changes)
    for j,r in enumerate(split(1434,data)):
        if r['jp']!=changes.get(r['id'],{}).get('en',rows[j]['jp']):raise ValueError(j)
    print(len(changes),'rows',len(data),'bytes',len(repack(1434,data)),'of',hdr(1434)[2]*2048)
    if write:
        path=EN/'D1434.json'
        if path.exists() and load(path)!=list(changes.values()):raise ValueError('Review prior work first')
        save(path,list(changes.values()))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--show',action='store_true')
    p.add_argument('--labels',action='store_true')
    p.add_argument('--write',action='store_true')
    args=p.parse_args()
    if args.labels:labels(args.write)
    else:main(sys.stdin.read().splitlines(),args.write,args.show)
