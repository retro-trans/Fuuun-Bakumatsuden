"""Enter the Chapter 1 inn mission from the private Estate checkpoint."""
import argparse,re
import replay
from replay import Session,emu,bios,VERSION,OUTPUT,translations
from hq_test import verify

route=[('select','4+circle 400'),('brief','4+circle 350'),('skills','4+left 45'),
       ('team','4+right 45 4+circle 400'),('accept','4+down 30 4+circle 210'),
       ('battle','4+circle 540 420 200'),('pause','5+start 50 4+up 13 4+up 20 4+circle 90'),
       ('pause-skills','4+right 45')]
def test(src,execute):
    if not re.fullmatch('v'+VERSION.replace('.','')+r'_\d{8}_\d{6}_hq',src):raise ValueError(src)
    state=emu/'runs'/src/'estate.p2s'
    replay.out=replay.out.with_name(replay.out.name+'_inn')
    text=translations()['D1436.008']['en'].encode()+b'\0'
    print(OUTPUT,state,replay.out,route,text,flush=True)
    if not execute:return
    replay.out.mkdir(parents=True)
    with Session(bios,OUTPUT) as g:
        replay.game=g
        g.load_state(state)
        for name,steps in route:
            replay.play(name,steps)
            if name in ('select','skills','team','battle','pause'):
                g.save_state(replay.out/(name+'.p2s'))
            if name=='skills':verify(g,1647,[0])
            if name=='battle':verify(g,971,[2,3,5,7,15,29])
            if name=='pause':
                if text!=g.read_memory(0x48fa06,len(text)):raise ValueError('Unexpected mission')
                verify(g,968,[2])
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('hq_run')
    p.add_argument('--run',action='store_true')
    args=p.parse_args()
    test(args.hq_run,args.run)
