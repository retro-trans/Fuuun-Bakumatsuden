"""Exercise Edit Arts with a private HQ checkpoint, with optional RAM-only preview."""
import argparse,re
import replay,arts
from replay import emu,bios,OUTPUT,VERSION,Session,play
from build import translations,art,exe
from records import DELTA,entry,unpack,cstr
from tim2 import pictures

def overlay(g,tr,code):
    # Locate the original packed planes from the loaded menu. Do not touch pointers.
    d=unpack(entry(982))
    data,_=art(d,{k:v for k,v in tr.items() if k.startswith('T982.')})
    ram=g.read_memory(0,0x2000000)
    desc=list(pictures(d))
    o,n=desc[3][4:6]
    base=ram.index(d[o:o+n])-o
    for j,_,_ in arts.artwork():
        o,n=desc[j][4:6]
        assert ram[base+o:base+o+n]==d[o:o+n],j
        g.write_memory(base+o,data[o:o+n])
    for a,n in [(arts.MOVES,492*24),(arts.TEAM,56*176),(0x393f20,0x6c0),
                (0x394760,128),(0x37b8b0,144),(0x393ec0,16),*[(x,24) for x in arts.DIGITS]]:
        g.write_memory(a,code[a-DELTA:a-DELTA+n])
    for a,b in arts.hooks().items():g.write_memory(a,b)

def lines(g,limit=20):
    d=g.read_memory(0xef2be0,96*limit)
    return [d[a:a+96].split(b'\0')[0] for a in range(0,len(d),96)]

def check_menu(g,menu,code):
    text=lines(g,48)
    match={'forms':[b'Glide Blade',b' 3x',b'First Thrust',b' 4x'],
           'drawing':[b'Night Crow',b' 1x',b'Quick Draw'],
           'auto':[b'Glide Blade',b'First Thrust',b'Night Crow'],
           'skills':[b"View the list of skills you've learned."],
           'combos':[cstr(code,arts.TEAM+176*i) for i in range(7)]}
    for s in match[menu]:
        if s not in text:raise ValueError((menu,s))

def probe(g,code,folder):
    # The first seven rows are present in both route lists. Verify every name
    # here, including alternate-route and capture variants, without changing IDs.
    for start in range(0,56,7):
        g.load_state(folder/'arts.p2s')
        g.write_memory(0x48a390+0x3cdc,b'\1'*52)
        for j in range(7):
            s=cstr(code,arts.TEAM+176*(start+j))
            g.write_memory(arts.TEAM+176*j,s.ljust(28,b'\0'))
        for _ in range(4):
            g.step(4,['down'])
            g.step(24,[])
        g.step(4,['circle'])
        pic,_,_=g.step(215,[])
        text=lines(g,36)
        for j in range(7):
            s=cstr(code,arts.TEAM+176*(start+j))
            if s not in text:raise ValueError(('team move',start+j,s,text))
        if start in (7,21,49):pic.save(replay.out/f'combo{start}.png')
    print('All 56 team move names matched',flush=True)
    for label in ('forms','drawing'):
        g.load_state(folder/'arts.p2s')
        if label=='drawing':
            g.step(4,['down'])
            g.step(24,[])
        g.step(1,['circle'])
        point=replay.out/(label+'-render.p2s')
        g.set_breakpoint(0x1f5470)
        hit=g.run_until_breakpoint(125)
        g.clear_breakpoints()
        if hit['reason']!='breakpoint':raise ValueError((label,hit))
        g.save_state(point)
        if label=='forms':
            # Test every action in the two list slots. Keep attack data untouched.
            for start in range(0,492,2):
                g.load_state(point)
                expected=[]
                for offset,dest in enumerate([78,85]):
                    s=cstr(code,arts.MOVES+(start+offset)*24)
                    expected.append(s)
                    g.write_memory(arts.MOVES+dest*24,s.ljust(13,b'\0'))
                pic,_,_=g.step(3,[])
                text=lines(g,10)
                if [text[0],text[6]]!=expected:raise ValueError((start,expected,text))
                if start in (62,94,176,490):g.step(90,[])[0].save(replay.out/f'action{start}.png')
            print('All 492 action labels matched',flush=True)
        else:
            for i in range(14):
                g.load_state(point)
                pointer=code[0x366b20+4*i-DELTA:0x366b24+4*i-DELTA]
                g.write_memory(0x366b20,pointer)
                pic,_,_=g.step(4,[])
                expected=cstr(code,int.from_bytes(pointer,'little')).splitlines()
                text=lines(g,16)
                if text[6:6+len(expected)]!=expected:raise ValueError((i,expected,text))
                if i in (6,9,10,13):g.step(90,[])[0].save(replay.out/f'help{i}.png')
            print('All 14 help panels matched',flush=True)

def run(src,overlay_version,execute):
    suffix='arts'
    version=overlay_version or VERSION
    if not re.fullmatch(r'0\.\d+\.\d+',version) or not re.fullmatch('v'+version.replace('.','')+r'_\d{8}_\d{6}_hq',src):
        raise ValueError(src)
    iso=OUTPUT.with_name(OUTPUT.name.replace(VERSION,version))
    start=emu/'runs'/src/'arts.p2s'
    if overlay_version:suffix='previewarts'
    replay.out=replay.out.with_name(replay.out.name+'_'+suffix)
    tr=translations()
    code,_=exe(tr)
    print(iso,replay.out,start,flush=True)
    print('Forms, Draw Skills, Auto, Skills, Combos.',tr['E2A6498']['en'],tr['E2CD960']['en'])
    if not execute:return
    replay.out.mkdir(parents=True)
    with Session(bios,iso) as g:
        replay.game=g
        for i,menu in enumerate(('forms','drawing','auto','skills','combos')):
            g.load_state(start)
            if overlay_version:overlay(g,tr,code)
            if menu=='combos':
                g.write_memory(0x48a390+0x3cdc,b'\1'*52)
            play(menu,'4+down 24 '*i+'4+circle 215')
            check_menu(g,menu,code)
            print([x.decode('cp932','replace') for x in lines(g,16) if x],flush=True)
            if menu=='forms':
                play('edit','4+circle 80')
                play('cards','4+circle 65')
                play('card2','4+down 30')
            elif menu=='drawing':
                play('choose','4+circle 80')
            elif menu=='skills':
                play('list','4+down 20 '*5+'4+circle 100')
                play('info','4+circle 50')
            elif menu=='combos':
                play('late','4+down 15 '*19)
                if b'Tanaka Shinbei' not in lines(g,42):raise ValueError(lines(g,42)[34:41])
                play('previous','4+up 20')
                if b'Okada Izo' not in lines(g,42):raise ValueError(lines(g,42)[34:41])
                print('Checked Tanaka Shinbei and Okada Izo in the scrolling list',flush=True)
        if not overlay_version:probe(g,code,start.parent)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('run_name')
    p.add_argument('--overlay',help='Older local ISO version for disposable layout previews')
    p.add_argument('--run',action='store_true')
    a=p.parse_args()
    run(a.run_name,a.overlay,a.run)
