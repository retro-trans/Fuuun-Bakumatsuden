"""Additional executable inventory, ID lookup and offline state inspection."""
import argparse,collections,re,zipfile,struct,zlib
import zstandard
from records import DELTA,EN,GROUPS,load,save,source,ROOT,elf,cstr,u,TOKEN,fingerprint,ui
from tim2 import pictures
from disc import files
from vwf import pixels

POINTERS=0x33ea10
END=0x343b34
POOL=0x37c3d0
LIMIT=0x392e30
def message_ranges(game):
    # EE 0x1c0950 looks up inclusive ranges, then indexes a pointer array.
    seen=set()
    for p in range(0x343b40,0x343de0,16):
        first,last,base,flag=struct.unpack_from('<iiIi',game,p-DELTA)
        if (first,last,base,flag)==(-1,-1,0,-1):return
        if not (0<=first<=last and first not in seen and flag==-1 and
                POINTERS<=base and base%4==0 and base+(last-first)*4<END):
            raise ValueError(hex(p))
        for n in range(first,last+1):
            if n in seen:raise ValueError(n)
            seen.add(n)
        yield first,last,base
    raise ValueError('Missing message range terminator')

def messages(game):
    numbers={}
    for first,last,base in message_ranges(game):
        for n in range(first,last+1):
            ptr=base+4*(n-first)
            if ptr in numbers:raise ValueError(hex(ptr))
            numbers[ptr]=n
    for p in range(POINTERS,END,4):
        a=u(game,p-DELTA)
        if not a:continue
        if not POOL<=a<LIMIT:raise ValueError(hex(p))
        b=cstr(game,a)
        t=b.decode('cp932')
        num=numbers[p]
        match=re.fullmatch(r'([０-９]+)です。|(?:No\. )?([0-9]+)',t)
        numeric=match and int(match[1] or match[2])==num
        yield dict(id=f'M{p:06X}',ptr=p,address=a,sig=fingerprint(b),jp=t,tokens=TOKEN.findall(t),
                   number=num,status='numeric test line' if numeric else 'pending')

def relocate(game,changes):
    # Preserve each pointer, including duplicate strings with a different context.
    result=bytearray(game)
    cursor=POOL
    placed={}
    result[POOL-DELTA:LIMIT-DELTA]=bytes(LIMIT-POOL)
    for r in sorted(messages(game),key=lambda r:r['address']):
        line=changes.get(r['id'])
        if line:
            if r['sig']!=line['sig'] or TOKEN.findall(line['en'])!=r['tokens'] or '\0' in line['en']:raise ValueError(r['id'])
            raw=line['en'].encode('ascii')
        else:raw=cstr(game,r['address'])
        k=(r['address'],raw)
        if k not in placed:
            if not changes:cursor=r['address']
            if cursor+len(raw)>=LIMIT:raise ValueError('ELF message pool full')
            placed[k]=cursor
            result[cursor-DELTA:cursor-DELTA+len(raw)]=raw
            cursor+=len(raw)+1
        struct.pack_into('<I',result,r['ptr']-DELTA,placed[k])
    return result

def state(path,name='eeMemory.bin'):
    with zipfile.ZipFile(path) as z:
        info=z.getinfo(name)
        if info.compress_type!=93:return z.read(name)
        with open(path,'rb') as f:
            f.seek(info.header_offset+26)
            a,b=struct.unpack('<HH',f.read(4))
            f.seek(a+b,1)
            result=zstandard.ZstdDecompressor().decompress(f.read(info.compress_size),max_output_size=info.file_size)
            if len(result)!=info.file_size or zlib.crc32(result)!=info.CRC:raise ValueError(name)
            return result

def review_literal(r,fields):
    """Explain extra CP932 hits on this disc. Keep all hits for local audit."""
    a=int(r['id'][1:],16)
    if a<0x286000:return 'instruction bytes'
    if a in (0x33dd60,0x33dd70):return 'alternate name components'
    if a==0x2b7b34:return 'hidden equipment slot'
    if a in (0x37ae58,0x37ae68):return 'player substitution markers'
    if 0x37b008<=a<=0x37b090:return 'original ranking names'
    if a==0x394c50:return 'memory card icon title'
    if a==0x393740:return 'inside translated date slot'
    if 0x330fd0<=a<0x334340:return 'original name fields and readings'
    if a+2 in fields and fields[a+2] in ('action_name','team_move'):
        return 'translated move with leading binary data'
    if 0x2a2000<=a<0x2d0000 or 0x344000<=a<0x378000 or 0x39b000<=a<0x39c000:
        return 'apparent binary data, retain for audit'
    return 'unresolved'

def picture_group(i,j):
    # Source group only. Translation is recorded independently for each picture.
    if i==0:return 'glyphs'
    if i<=547:return 'scenery, signs and objects'
    if i<=961:return 'models, clothing and effects'
    if (i,j) in {(962,12),(975,0),(989,4),(989,6)}:return 'logo or faction emblem'
    if i<=1159:return 'menus, HUD and effects'
    if i<=1161:return 'portraits'
    if i<=1163:return 'equipment icons'
    if i==1164:return 'movie thumbnails'
    if i<=1334:return 'portraits, scenery and props'
    if i<=1416:return 'event images and effects'
    if i<=1565:return 'title cards and backgrounds'
    if i<=1635:return 'equipment illustrations'
    if i<=1693:return 'maps'
    if i<=1803:return 'location previews'
    return 'character illustrations'

def report(write=False):
    from build import translations, VERSION
    tr=translations()
    msgs=list(messages(elf))
    if relocate(elf,{})!=elf:raise ValueError('message pool is not lossless')
    tally=collections.Counter(r['status'] for r in msgs)
    print('ELF pointer records',tally)
    ids={r['id'] for r in msgs}
    ids.update(r['id'] for r in ui())
    tables={}
    for i,group in GROUPS.items():
        rows=load(source/f'D{i}.json')
        active=[r for r in rows if r and r['status']=='pending']
        ids.update(r['id'] for r in active)
        tables[i]=dict(group=group,slots=len(rows),active=len(active),translated=sum(r['id'] in tr for r in active))
    inventory=load(source/'inventory.json')
    pics=[]
    for row in inventory['entries']:
        if not row.get('tim2'):continue
        i=row['index']
        data=(source/f'{i:04}.bin').read_bytes()
        for j,(p,w,h,t,o,n,pal,c) in enumerate(pictures(data)):
            key=f'T{i}.{j:03}'
            ids.add(key)
            pics.append(dict(id=key,header=p,offset=o,w=w,h=h,format=t,bytes=n,clut_bytes=pal,
                             group=picture_group(i,j),status='translated' if key in tr else 'original'))
    cues=load(ROOT/'work/ui/movie_cues.json')
    ids.update(c['id'] for c in cues)
    if set(tr)-ids:raise ValueError(set(tr)-ids)
    print('TIM2 pictures',len(pics))
    cats=collections.Counter()
    for r in tables.values():cats[r['group']]+=r['active']
    print(cats)
    print('Status by ID group',collections.Counter(k[0] for k in tr))
    # Strict secondary pass through the remaining NUL-delimited ELF literals.
    # Keep half-width-only strings in the broader candidate file, not the tally.
    candidates=[r for r in load(source/'candidates.json') if not POOL<=int(r['id'][1:],16)<LIMIT
                and r['id'] not in ids and re.search('[ぁ-ヿ一-龯]{2,}',r['jp'])]
    fields={r['addr']:r['group'] for r in ui()}
    for r in candidates:r['classification']=review_literal(r,fields)
    classified=collections.Counter(r['classification'] for r in candidates)
    print('Secondary ELF scan',classified)
    ranges=[]
    for first,last,ptr in message_ranges(elf):
        group=[r for r in msgs if first<=r['number']<=last]
        ranges.append(dict(first=first,last=last,base=f'M{ptr:06X}',null=last-first+1-len(group),
                           numeric=sum(r['status']=='numeric test line' for r in group),
                           translated=sum(r['id'] in tr for r in group),
                           remaining=sum(r['status']=='pending' and r['id'] not in tr for r in group)))
    import event_names
    events=event_names.check(tr)
    by_picture={}
    for group in sorted({r['group'] for r in pics}):
        by_picture[group]=dict(collections.Counter(r['status'] for r in pics if r['group']==group))
    if sum(sum(t.values()) for t in by_picture.values())!=len(pics):raise ValueError('picture count')
    counts=dict(build=VERSION,tables=tables,elf_message_slots=(END-POINTERS)//4,elf_messages=dict(tally),
                target_plates=dict(rows=len(events),names=len(set(v[2] for v in events.values())),
                                   affiliations=len(set(v[3] for v in events.values())),
                                   by_member=dict(collections.Counter(v[0] for v in events.values())),
                                   source='Reuses speaker and affiliation records'),
                speaker_labels=224,battle_affiliations=32,
                message_status_definitions={'pending':'Source candidates including translated messages','numeric test line':'1,869 number sentences formatted as No.NNNN, 51 bare IDs unchanged. Trigger unknown.'},
                message_ranges=ranges,
                message_alignment_slots=(END-POINTERS)//4-sum(r['last']-r['first']+1 for r in ranges),
                messages_remaining=sum(r['status']=='pending' and r['id'] not in tr for r in msgs),
                table_rows_remaining=sum(t['active']-t['translated'] for t in tables.values()),
                retained_in_remaining={},pictures_by_group=by_picture,
                original_picture_policy='Unedited images include ornamental Japanese, emblems, logos, background writing and source fonts. See docs/asset_review.md.',
                null_message_slots=(END-POINTERS)//4-len(msgs),
                ui=len(list(ui())),other_elf_candidates=len(candidates),candidate_classification=dict(classified),pictures=len(pics),
                movie_cues=dict(collections.Counter(c['movie'] for c in cues if c['id'] in tr)),
                movies=[k for k in files if k.endswith('.PSS')],translated=dict(collections.Counter(k[0] for k in tr)))
    print('Additional candidates',len(candidates))
    if write:
        save(source/'M.json',msgs)
        save(source/'elf_review.json',candidates)
        save(source/'pictures.json',pics)
        save(ROOT/'docs/coverage.json',counts)

def find(query):
    from build import translations
    tr=translations()
    locations=load(ROOT/'work/locations.json') if (ROOT/'work/locations.json').exists() else {}
    if query.startswith('V') and query in tr:
        print(query,locations.get(query,{}),tr[query]['status'],tr[query]['en'])
        return
    for name in ['ui','M',*[f'D{i}' for i in GROUPS],'pictures','elf_review']:
        if not (source/f'{name}.json').exists():continue
        for r in load(source/f'{name}.json'):
            if not r:continue
            key=r['id']
            t=tr.get(key,{}).get('en','')
            if not (query==key or query.lower() in t.lower() or query in r.get('jp','')):continue
            print(key,locations.get(key,{}),tr.get(key,r).get('status'),t, 'speaker',r.get('speaker'),
                  'message',r.get('number'))
            if query==key:return
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--write',action='store_true')
    parser.add_argument('--find')
    parser.add_argument('--state',type=str)
    parser.add_argument('--part',default='eeMemory.bin')
    parser.add_argument('--offset',type=lambda s:int(s,0),default=0)
    args=parser.parse_args()
    if args.state:
        d=state(ROOT/'work/emulator/states'/(args.state+'.p2s'),args.part)
        print(len(d),d[args.offset:args.offset+32].hex())
    elif args.find:find(args.find)
    else:report(args.write)
