"""Build a sector-preserving English test disc. Default action is a dry run."""
import os,subprocess,hashlib,sys,struct,collections
from noto import face as noto_face
from disc import ROOT,ISO,files,dat,elf,toc,entry,hdr,unpack,check,source,u,SHA
from records import ui,DELTA,EN,save,load,fingerprint,cstr,TOKEN,join,split,GROUPS
from archive import repack
from tim2 import pictures
from vwf import hooks,BASE,pixels,dialogue_width
from labels import compile_label
from title_cards import compile_card
from missions import validate as validate_mission
from narration import validate as validate_narration
import history,equipment,training,recruitment,profiles,field_text
import speakers,estate,boards,summary_ui
import arts,legend_menu,mode_labels,trials,mode_results,banners
import captions,archive_extras,event_art,event_names,extra_labels,legacy_ui
import demo_panels,noto
VERSION='0.1.55'
OUTPUT=ROOT/'work/output'/f'Fuuun-Bakumatsuden-EN-{VERSION}.iso'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def translations():
    result={}
    for path in sorted(EN.glob('*.en.json')):
        for r in load(path):
            if r['id'] in result or r['status']!='reviewed' or not r['en'].isascii() or '\0' in r['en']:
                raise ValueError(r)
            result[r['id']]=r
    return result
def exe(rows):
    d=bytearray(elf)
    start=0x3954a0
    d[start-DELTA:0x397730-DELTA]=bytes(0x397730-start)
    event_names.check(rows)
    locations=archive_extras.options(d,rows)
    for r in ui():
        if r['group']=='secondary_option':continue
        if r['group'] in ('speaker','hud_team','board','name_display','trial_title'):continue
        t=rows[r['id']]
        txt=t['en']
        if t['sig']!=r['sig'] or TOKEN.findall(txt)!=r['tokens'] or txt.count('\n')!=r['jp'].count('\n'):raise ValueError(t)
        line=max(map(pixels,txt.split('\n')))
        if r['group'] in ('action_name','team_move','art_help','hit_count','team_rule','art_label'):arts.validate(r,txt)
        elif r['group']=='school':boards.check(r,txt)
        elif r['group'] in ('topic','drill'):training.validate_label(r,txt)
        elif r['group'] in equipment.LIMITS:equipment.validate_label(r,txt)
        elif r['group'].startswith('profile_') or r['group'] in ('save_label','estate_date','results','trial','secondary_label'):
            if not txt.isprintable() or (not r['refs'] and len(txt)>=r['slot']):raise ValueError(t)
        elif 'slot' in r:history.validate_label(r,txt)
        if r['group'] in ('status','arts','settings') and (len(txt)>39 or line>330):
            raise ValueError(('Ticker crosses texture boundary',t))
        if r['group']=='legend' and (len(txt)>25 or not txt.isprintable() or line>210):raise ValueError(t)
        if line>(440 if r['refs'] else 510) or max(map(len,txt.split('\n')))>52:raise ValueError((r['id'],line))
        raw=txt.encode()+b'\0'
        addr=r['addr']
        if r['refs']:
            addr=start
            start+=(len(raw)+3)&~3
            if start>BASE:raise ValueError('Card pool full')
            for ref in r['refs']:struct.pack_into('<I',d,ref-DELTA,addr)
        else:
            n=r.get('slot',64 if r['group']=='title' else len(cstr(elf,addr))+1)
            if r['group']=='title' and len(txt)>8:raise ValueError(t)
            if len(raw)>n:raise ValueError(('slot',r['id'],n,len(raw)))
            raw=raw.ljust(n,b'\0')
        d[addr-DELTA:addr-DELTA+len(raw)]=raw
        locations[r['id']]=dict(address=addr,width=line,refs=r['refs'])
    lessons={k:t for k,t in rows.items() if k.startswith('M') and training.FIRST<=int(k[1:],16)<training.END}
    field={k:t for k,t in rows.items() if k.startswith('M') and k not in lessons}
    locations.update(training.insert(d,lessons))
    locations.update(field_text.insert(d,field))
    field_text.verify(d,field)
    locations.update(speakers.install(d,rows))
    locations.update(boards.install(d,rows))
    trials.install(d,rows,locations)
    locations.update(summary_ui.install(d,rows))
    if any(d[captions.START-DELTA:speakers.FIRST-DELTA]):raise ValueError('Field pool reaches caption code')
    if start>summary_ui.NAME:raise ValueError('Prompt pool reaches board code')
    patches=[pair for group in (hooks(),speakers.hooks(),estate.hooks(rows),boards.hooks(),summary_ui.hooks(),arts.hooks(),legend_menu.hooks(),trials.hooks(),event_names.hooks(),captions.hooks()) for pair in group.items()]
    end=0
    for a,code in sorted(patches):
        if a<end:raise ValueError(('Hook overlap',hex(a),hex(end)))
        end=a+len(code)
        d[a-DELTA:a-DELTA+len(code)]=code
    speakers.verify(d,rows)
    print(f'{len(locations)} UI records, pool ends at {start:X}, VWF at {BASE:X}')
    assert len(d)==len(elf)
    return bytes(d),locations
def glyphs(w,h,colors,text):
    # Rasterize English glyphs directly to the native 4-bit alpha palette.
    lines=text.split('\n')
    for size in range(19,11,-1):
        font=noto_face('heading' if text in ['Yes','No'] else 'body',size)
        masks=[font.getmask(s,mode='L') for s in lines]
        if all(m.size[0]<=w-3 and m.size[1]<=h//len(lines)-2 for m in masks):break
    else:raise ValueError((text,w,h))
    alphas=colors[3:64:4]
    if len(alphas)!=16 or alphas[0] or max(alphas)!=128:raise ValueError((text,alphas))
    lut=[min(reversed(range(16)) if colors[4:7]==bytes(3) else range(16),key=lambda j:abs(alphas[j]*255-128*x)) for x in range(256)]
    data=bytearray(w*h//2)
    for j,m in enumerate(masks):
        mw,mh=m.size
        x=(w-mw)//2
        y=((2*j+1)*h//len(lines)-mh)//2
        for k,v in enumerate(m):
            pos=w*(y+k//mw)+x+k%mw
            data[pos//2]|=lut[v]<<(4*(pos%2))
    return data
def art(raw,rows):
    d=bytearray(raw)
    pics=list(pictures(d))
    loc={}
    for key,r in rows.items():
        p,w,h,t,o,n,pal,c=pics[int(key.split('.')[1])]
        i,j=map(int,key[1:].split('.'))
        padding=n-w*h//(2 if t==4 else 1)
        if t not in (4,5) or fingerprint(raw[o:o+n])!=r['sig']:raise ValueError(key)
        if padding and (i,j) not in legacy_ui.TEXT and (i,j) not in demo_panels.TEXT:raise ValueError(key)
        if key=='T988.000':
            d[o:o+n]=compile_label(raw[o:o+n],w,h,t,key,r['en'])
        elif (i,j) in demo_panels.TEXT:
            d[o:o+n]=demo_panels.render(i,j,raw[o:o+n],w,h,t,r['en'],raw[o+n:o+n+pal])
        elif (i,j) in legacy_ui.TEXT:
            d[o:o+n]=legacy_ui.render(i,j,raw[o:o+n],w,h,t,r['en'],raw[o+n:o+n+pal])
        elif 1002<=i<=1058 and j in (0,2):
            d[o:o+n]=banners.render(i,j,raw[o:o+n],w,h,t,r['en'])
        elif (i,j) in extra_labels.TEXT:
            d[o:o+n]=extra_labels.render(i,j,raw[o:o+n],w,h,t,r['en'],raw[o+n:o+n+pal])
        elif (i,j) in event_art.PICTURES:
            d[o:o+n]=event_art.render(i,j,raw[o:o+n],w,h,t,r['en'],raw[o+n:o+n+pal])
        elif i==1164:
            d[o:o+n]=archive_extras.render(raw[o:o+n],raw[o+n:o+n+pal],r['en'])
        elif (i,j) in mode_results.PICTURES:
            d[o:o+n]=mode_results.render(i,j,raw[o:o+n],w,h,t,r['en'])
        elif (i,j) in trials.PICTURES:
            d[o:o+n]=trials.render(i,j,raw[o:o+n],w,h,t,r['en'])
        elif 1647<=i<=1654 and j==0:
            from floors import compile_map
            d[o:o+n]=compile_map(i,raw[o:o+n],r['en'],raw[o+n:o+n+pal])
        elif i==992 or 1417<=i<=1430 or 1482<=i<=1565:
            d[o:o+n]=compile_card(i,j,r['en'],raw[o:o+n],raw[o+n:o+n+pal])
        elif (i,j) in mode_labels.SHARED or (i,j) in mode_labels.UNIQUE or (i,j) in summary_ui.COPIES or i in (962,963,964,968,970,971,976,979,980,981,982,983,984,986,989,993,996,997,1061,1145,1147,1148,1149,1150,1151,1152,1153,1156,1159) or (i==973 and j not in (8,9,11)):
            d[o:o+n]=compile_label(raw[o:o+n],w,h,t,key,r['en'])
        else:d[o:o+n]=glyphs(w,h,d[o+n:o+n+pal],r['en'])
        loc[key]=dict(offset=o,w=w,h=h,size=n,sig=fingerprint(d[o:o+n]))
    if 'T983.039' in rows:d=profiles.palettes(d)
    if 'T963.070' in rows:d=boards.layout(d)
    if 'T985.002' in rows:trials.widen_styles(d,985)
    if 'T987.001' in rows:trials.widen_styles(d,987)
    if 'T988.000' in rows:estate.day_layout(d)
    return bytes(d),loc
def plan(rows):
    # The scroll counter in this build is dedicated to the English D1438.
    original=list(split(1438,unpack(entry(1438))))
    if {r['id'] for r in original if r['jp']}!={k for k in rows if k.startswith('D1438.')}:
        raise ValueError('Incomplete Legends narration')
    game,loc=exe(rows)
    table=bytearray(toc)
    edits={files['SLPM_658.13'][0]:game}
    groups=collections.defaultdict(dict)
    for member in noto.CELLS:groups[member]={}
    for key,r in rows.items():
        if key[0] in 'DT':groups[int(key[1:].split('.')[0])][key]=r
    for i,group in groups.items():
        first,n,sectors,movie,expanded=hdr(i)
        raw=unpack(entry(i))
        if i in GROUPS:
            if i<1432:
                for r in group.values():
                    lines=r['en'][5:].split('\n')
                    if len(lines)>2 or any(dialogue_width(s)>480 or not s.isprintable() or '%' in s for s in lines):raise ValueError(r)
            elif i==1432:
                equipment.check(group,list(split(i,raw)))
            elif i==1433:
                history.check(group,list(split(i,raw)))
            elif i==1434:
                profiles.check(group,list(split(i,raw)))
            elif i==1435:
                training.check(group,list(split(i,raw)))
            elif i==1436:
                for r in group.values():validate_mission(r['en'])
            elif i==1437:
                recruitment.check(group,list(split(i,raw)))
            elif i==1438:
                for r in group.values():
                    validate_narration(r['en'])
                    j=int(r['id'].split('.')[1])
                    if j%2==0 and original[j+1]['jp'] and r['en'].count('\n')!=16:
                        raise ValueError(('Scroll gap',r['id']))
            else:raise ValueError(('Untested layout',i))
            data=join(i,list(split(i,raw)),group)
            if i==1432 and len(data)>equipment.CAPACITY:raise ValueError('Equipment allocation')
            if i==1434 and len(data)>65536:raise ValueError('Profile allocation')
            if i==1435 and len(data)>0x2800:raise ValueError('Training allocation')
            if i==1437 and len(data)>0x2800:raise ValueError('Recruitment allocation')
            if i==1433 and len(data)>len(raw):raise ValueError('Timeline table size')
            if i==1438 and len(data)>len(raw):raise ValueError('Legends narration size')
            sub={r['id']:dict(offset=r['offset']) for r in split(i,data) if r and r['id'] in group}
        elif i in noto.CELLS:data,sub=noto.render(i,raw),{}
        else:data,sub=art(raw,group)
        loc.update(sub)
        packed=repack(i,data)
        if movie or len(packed)>sectors*2048 or unpack(packed)!=data:raise ValueError(i)
        print(i,len(group),'records, stored',n,'->',len(packed),'capacity',sectors*2048)
        edits[dat+first*2048]=packed
        struct.pack_into('<I',table,20+i*20,len(packed))
        if expanded:struct.pack_into('<I',table,32+i*20,len(data))
    member=dat+hdr(1145)[0]*2048
    if member+len(edits[member])>captions.OFFSET:raise ValueError('Caption sectors occupied')
    edits[captions.OFFSET],movies=captions.compile_pack(rows)
    loc.update(movies)
    edits[files['BUILD.TOC'][0]]=bytes(table)
    if set(loc)!=set(rows):raise ValueError(set(loc)^set(rows))
    return edits,loc
def stream(edits,out=None,check_source=False):
    pos=0
    digest=hashlib.sha256()
    original=hashlib.sha256()
    def emit(b):
        digest.update(b)
        if out:out.write(b)
    with ISO.open('rb') as f:
        for offset,data in sorted(edits.items())+[(ISO.stat().st_size,b'')]:
            if offset<pos:raise ValueError('overlapping edits')
            while pos<offset:
                b=f.read(min(offset-pos,8<<20))
                if not b:raise EOFError()
                if check_source:original.update(b)
                emit(b);pos+=len(b)
            if check_source:original.update(f.read(len(data)))
            emit(data);pos+=len(data);f.seek(pos)
    if check_source and original.hexdigest()!=SHA:
        raise ValueError('Unexpected source ISO')
    return digest.hexdigest()
def verify(path,rows,loc):
    with path.open('rb') as f:
        f.seek(files['SLPM_658.13'][0])
        game=f.read(len(elf))
        field_text.verify(game,rows)
        speakers.verify(game,rows)
        for a,code in (hooks()|speakers.hooks()|estate.hooks(rows)|boards.hooks()|summary_ui.hooks()|arts.hooks()|legend_menu.hooks()|trials.hooks()|event_names.hooks()|captions.hooks()).items():assert game[a-DELTA:a-DELTA+len(code)]==code
        f.seek(files['BUILD.TOC'][0])
        table=f.read(len(toc))
        for i in noto.CELLS:
            sector,n,s,m,expanded=struct.unpack_from('<5I',table,16+20*i)
            assert (sector,s,m,expanded)==(hdr(i)[0],hdr(i)[2],0,hdr(i)[4]) and n<=s*2048
            f.seek(dat+sector*2048)
            assert unpack(f.read(n))==noto.render(i,unpack(entry(i)))
        captions.verify(f,rows)
        data={}
        for key,r in rows.items():
            a=loc[key]
            if key.startswith('V'):continue
            if key.startswith(('E','M')):
                for ref in a['refs']:assert u(game,ref-DELTA)==a['address']
                assert cstr(game,a['address'])==r['en'].encode(),key
                continue
            i=int(key[1:].split('.')[0])
            if i not in data:
                sector,n,s,m,expanded=struct.unpack_from('<5I',table,16+20*i)
                assert (sector,s,m)==(hdr(i)[0],hdr(i)[2],0) and n<=s*2048
                f.seek(dat+sector*2048)
                d=unpack(f.read(n))
                assert len(d)==(expanded or n)
                if i==983:assert d==profiles.palettes(d)
                if i in trials.STYLE_ROWS:
                    for p in trials.STYLE_ROWS[i]:
                        assert struct.unpack_from('<4I',d,p+24)==(0,18,153,36)
                if i==963:assert d[0x35180:0x36200]==boards.layout(unpack(entry(i)))[0x35180:0x36200]
                data[i]=list(split(i,d)) if i in GROUPS else d
            j=int(key.split('.')[1])
            if key.startswith('D'):assert data[i][j]['jp']==r['en'],key
            else:
                offset=a['offset']
                assert fingerprint(data[i][offset:offset+a['size']])==a['sig'],key
    print('Re-extracted and matched',len(rows),'records')
def streamed_delta(rows,edits,loc,write):
    """Feed the expected bytes to xdelta. Decode the patch to make the ISO."""
    x=next((ROOT/'work/bin').rglob('xdelta3.exe'))
    tmp=OUTPUT.with_suffix('.partial')
    patch=OUTPUT.with_suffix('.xdelta.partial')
    # Windows xdelta3 cannot derive an application header from a pipe.
    # Use the standard VCDIFF stream, with source and target SHA-256 checked here.
    encode=[x,'-e','-c','-A','-s',ISO]
    decode=[x,'-d','-s',ISO,patch,tmp]
    print('Stream build',len(rows),'IDs',encode,decode)
    if not write:return
    if tmp.exists() or patch.exists():raise FileExistsError('Check partial build files')
    with patch.open('xb') as out, subprocess.Popen(encode,stdin=subprocess.PIPE,stdout=out) as proc:
        with proc.stdin as pipe:
            expected=stream(edits,pipe,check_source=True)
        if proc.wait():raise ValueError('xdelta encode failed')
    print('Checked source and generated patch',sha(patch),'expected disc',expected)
    subprocess.run(decode,check=True)
    verify(tmp,rows,loc)
    if sha(tmp)!=expected:raise ValueError('patch mismatch')
    tmp.replace(OUTPUT)
    patch.replace(OUTPUT.with_suffix('.xdelta'))
    save(ROOT/'work'/'locations.json',loc)
    print(OUTPUT,expected,'Verified delta',sha(OUTPUT.with_suffix('.xdelta')))
def main():
    rows=translations()
    edits,loc=plan(rows)
    print('Example',rows['E396080']['en'].replace('\n',' / '),loc['E396080'])
    if '--stream-delta' in sys.argv:
        return streamed_delta(rows,edits,loc,'--write' in sys.argv)
    if not set(sys.argv)&{'--write','--verify','--delta'}:return
    check()
    if '--write' in sys.argv:
        tmp=OUTPUT.with_suffix('.partial')
        with tmp.open('wb') as out:expected=stream(edits,out)
        verify(tmp,rows,loc)
        if sha(tmp)!=expected:raise ValueError('output mismatch')
        tmp.replace(OUTPUT)
        save(ROOT/'work'/'locations.json',loc)
    else:
        expected=stream(edits)
        verify(OUTPUT,rows,loc)
        if sha(OUTPUT)!=expected:raise ValueError('disc mismatch')
    print(OUTPUT,expected)
    if '--delta' in sys.argv:
        x=next((ROOT/'work/bin').rglob('xdelta3.exe'))
        delta=OUTPUT.with_suffix('.xdelta')
        temp=OUTPUT.with_suffix('.check')
        subprocess.run([x,'-f','-e','-s',ISO,OUTPUT,delta],check=True)
        subprocess.run([x,'-f','-d','-s',ISO,delta,temp],check=True)
        if sha(temp)!=expected:raise ValueError('patch mismatch')
        temp.unlink()
        print('Verified delta',sha(delta))
if __name__=='__main__':main()
