"""Fresh, silent regression run against the local output. No state loads."""
from build import OUTPUT,VERSION,translations
from disc import ROOT,files,u,unpack,dat
from records import split
import sys,os,time
from pathlib import Path
emu=ROOT/'work/emulator'
sys.path.insert(0,str(emu/'pcsx2/pcsx2-gsrunner'))
from headless import Session
bios=Path(os.getenv('PS2_BIOS',Path.home()/'Documents/PCSX2/bios/scph39001.bin'))
out=emu/'runs'/time.strftime('v'+VERSION.replace('.','')+'_%Y%m%d_%H%M%S')
# Number of frames, held button, then neutral frames. Japanese pad convention.
route=[
('card','470'),('yes','4+circle 90 4+left 16'),('warning','5+circle 540'),
('fiction','260'),('title','410 5+start 210'),('main','4+start 80'),
('system','4+up 30 4+circle 350'),('display','4+circle 180'),
('sound','4+cross 24 4+down 24 4+circle 165'),
('controls','4+cross 24 4+down 24 4+circle 60 4+circle 160'),
('back','4+cross 24 4+cross 24 4+cross 240'),
('story','5+start 90 5+circle 280'),('difficulty','4+circle 310'),
('side','4+circle 300'),('name','4+circle 165'),('given','4+start 60 4+circle 60'),
('confirm','4+start 20 4+circle 100'),('intro','4+circle 360'),('incident','5+start 370'),
('loaded','210 240'),('cutscene','600 600 300')]
combat=[
    ('line_06_late','190 240 185'),('line_07_late','185'),
    ('ambush','240 340 20 230 130'),('battle','125'),
    ('pause','5+start 50'),('objective','4+up 13 4+up 20 4+circle 90'),
    ('resume','4+cross 30 4+down 16 4+down 16 4+circle 60')]
def play(label,steps):
    for arg in steps.split():
        n,*btn=arg.split('+')
        pic,_,_=game.step(int(n),btn)
    print(label,steps,flush=True)
    if pic:pic.save(out/(label+'.png'))
    with (out/'steps.txt').open('a') as f:print(label,steps,file=f)
def archive(i):
    with OUTPUT.open('rb') as f:
        f.seek(files['BUILD.TOC'][0]+16+i*20)
        h=f.read(20)
        f.seek(dat+u(h)*2048)
        return unpack(f.read(u(h,4)))
def check_script(index):
    d=archive(index)
    rows=list(split(index,d))
    review=translations()
    for r in rows:
        if review[r['id']]['en']!=r['jp']:raise ValueError(r['id'])
    return d
def check_live(d):
    ram=game.read_memory(0,0x2000000)
    size=u(d)
    data=ram.find(d[size:])-size
    if data<0:raise ValueError(f'D{index} not intact in RAM. Inspect the captured route.')
    for pos in range(0,size,4):
        if u(ram,data+pos)!=data+u(d,pos):raise ValueError(('runtime pointer',pos))
    print(f'D{index} intact at',hex(data),'pointers',size//4)
    return data
def check_scroll(game,pages,object_addr):
    # Verify both passes of every line in the renderer, including page two.
    data=game.read_memory(object_addr,48)
    travel=360+24*(1+sum(t.count('\n') for t in pages))
    assert u(data,16)==travel,(u(data,16),travel)
    ram=game.read_memory(0,0x2000000)
    for page in pages:
        if not page:continue
        lines=[s.encode()+b'\0' for s in page.splitlines()]
        pos=0xef2d00-1
        for layer in range(2):
            while True:
                pos=ram.find(lines[0],pos+1,0xef2d00+96*64)
                if pos<0:raise ValueError(('Missing rendered lines',lines[0],layer))
                if all(ram.startswith(line,pos+j*96) for j,line in enumerate(lines)):
                    break
    return travel
if __name__=='__main__':
    shogunate='--shogunate' in sys.argv
    legends='--legends' in sys.argv
    if legends and shogunate:raise ValueError('Choose one route')
    index=1326 if shogunate else 1319
    samples=46 if shogunate else 22
    if legends:
        index=1315
        out=out.with_name(out.name+'_legends')
        route=route[:6]+[
            ('select','4+down 30 4+circle 350 270'),('new','4+circle 210'),
            ('title_card','4+circle 330'),('narration','500 450 450'),
            ('scroll','4+circle 600 530'),('end_intro','4+circle 540 350'),
            ('prepare','4+circle 360 155'),('brief','4+circle 400'),
            ('team','4+circle 440 350 4+circle 130'),('accept','4+down 30 4+circle 220'),
            ('cutscene','4+circle 450 450')]
        samples=10
        combat=[('dojo','5+start 530 350'),('pause','5+start 50'),
                ('brief_pause','4+up 13 4+up 20 4+circle 90')]
    if '--captions' in sys.argv:
        if legends:raise ValueError('Choose a Story path')
        route.insert(next(i for i,(label,_) in enumerate(route) if label=='incident'),('movie','400 280'))
    if shogunate:
        route=[(label,'4+right 48 '+s if label=='name' else s) for label,s in route]
        combat=[]
        out=out.with_name(out.name+'_shogunate')
    print(VERSION,OUTPUT,out,bios,index,route if legends else route[:2]+route[13:16]+route[17:],combat)
    if '--run' not in sys.argv:sys.exit()
    script=check_script(index)
    size=u(script)
    out.mkdir(parents=True)
    with Session(bios,OUTPUT) as game:
        for label,steps in route:
            if legends and label=='cutscene':
                game.save_state(out/'before_dojo.p2s')
                play('dojo_load','4+circle 300')
                for field in range(350,901,50):
                    play(f'dojo{field}','50')
                continue
            play(label,steps)
            if not legends and label in ('side','name'):
                game.save_state(out/(label+'.p2s'))
            if legends and label=='narration':
                d=archive(1438)
                base=game.read_memory(0,0x2000000).find(d)
                if base<0:raise ValueError('D1438 missing')
                pages=[translations()[f'D1438.{i:03}']['en'] for i in range(2)]
                print('Scroll at',hex(base),'travel',check_scroll(game,pages,0x113b8e0))
        location=check_live(script)
        game.save_state(out/'before_lines.p2s')
        for i in range(samples):
            play(f'line_{i:02}','60')
            if game.read_memory(location+size,len(script)-size)!=script[size:]:
                raise ValueError('Dialogue memory changed at sample '+str(i))
        assert check_live(script)==location
        game.save_state(out/'after_lines.p2s')
        for label,steps in combat:
            play(label,steps)
            if label=='brief_pause':
                row=list(split(1436,archive(1436)))[452]
                needle=translations()[row['id']]['en'].encode()+b'\0'
                assert row['jp'].encode('cp932')+b'\0'==needle
                assert game.read_memory(0x48fa06,len(needle))==needle
                where=game.read_memory(0,0x2000000).find(needle)
                if where<0:raise ValueError('D1436.452 missing')
                print('D1436.452 present at',hex(where))
            if label=='battle':
                pointer=u(game.read_memory(0x33edd0,4))
                msg=translations()['M33EDD0']['en'].encode()+b'\0'
                assert game.read_memory(pointer,len(msg))==msg
                game.save_state(out/'battle.p2s')
            if label=='objective':
                msg=translations()['D1436.000']['en'].encode()+b'\0'
                if msg not in game.read_memory(0,0x2000000):raise ValueError('Mission text missing')
