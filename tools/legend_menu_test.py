"""Capture the Legends menus and inspect only name lookups on a private boot."""
import sys
import replay
from replay import OUTPUT,Session,bios,play,archive
from hq_test import verify
from tim2 import pictures
from legend_menu import ORDER
from speakers import FIRST

STEPS=replay.route[:6]+[
    ('select','4+down 30 4+circle 350 270'),('new','4+circle 210'),
    ('title_card','4+circle 330'),('narration','500 450 450'),
    ('scroll','4+circle 600 530'),('end_intro','4+circle 540 350'),
    ('prepare','4+circle 360 155'),('brief','4+circle 400'),
    ('team','4+circle 440 350'),('question','4+circle 130')]

def probe(g,label):
    g.save_state(replay.out/(label+'.p2s'))
    g.set_breakpoint(0x1bac70)
    g.step(2,['circle'])
    g.step(1,[])
    calls=set()
    for _ in range(60):
        hit=g.run_until_breakpoint(450)
        if hit['reason']!='breakpoint':break
        r=g.get_registers()
        calls.add((hex((r['ra']&0xffffffff)-8),r['a0']&0xffff,r['a1']&0xffff))
        g.step_instruction()
    print('lookups',label,sorted(calls),flush=True)
    g.clear_breakpoints()
    g.load_state(replay.out/(label+'.p2s'))

def roster(g):
    g.load_state(replay.out/'select.p2s')
    verify(g,993,[17,18,19,26,45,46,47,53,55,64,66,68,70,72,73,74])
    verify(g,1145,list(range(12)))
    for i in range(1,5):play(f'right{i}','4+right 135')
    # Only the first four characters are available on the clean profile.
    # Exercise all names in Ryoma's space without changing the unlock flags.
    g.load_state(replay.out/'select.p2s')
    raw=archive(1145)
    def picture(j):
        o,n=list(pictures(raw))[j][4:6]
        return raw[o:o+n]
    ram=g.read_memory(0,0x2000000)
    selected=picture(8)
    addresses=[]
    start=0
    while (start:=ram.find(selected,start))>=0:
        addresses.append(start)
        start+=len(selected)
    if len(addresses)!=2:raise ValueError(addresses)
    for j,number in enumerate(ORDER):
        for address in addresses:g.write_memory(address,picture(j))
        play(f'plate{number:02}','12')
    # The two longest roster names use the original preparation scene.
    for n in (6,15):
        g.load_state(replay.out/'end_intro.p2s')
        g.write_memory(FIRST+18,g.read_memory(FIRST+6*n,2))
        play(f'header{n}','4+circle 360 155')
        play(f'strip{n}','4+circle 400 4+circle 440 350')

def run(execute,trace):
    replay.out=replay.out.with_name(replay.out.name+'_roster')
    print(OUTPUT,replay.out,trace,flush=True)
    if not execute:return
    replay.out.mkdir(parents=True)
    with Session(bios,OUTPUT) as g:
        replay.game=g
        for label,steps in STEPS:
            play(label,steps)
            if label in ('select','end_intro','prepare','brief','team'):
                if trace and label in ('end_intro','brief'):probe(g,label)
                else:g.save_state(replay.out/(label+'.p2s'))
        if not trace:roster(g)

if __name__=='__main__':run('--run' in sys.argv,'--trace' in sys.argv)
