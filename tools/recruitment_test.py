"""Cold-load Chapter 1, invite Mochizuki, then sample every reply in isolated RAM."""
import argparse,re,shutil
import replay
from replay import Session,bios,OUTPUT,emu,u,archive,translations
from hq_test import route,verify

def run(src,execute,all_lines):
    if not re.fullmatch(r'en_\d{8}_\d{6}',src):raise ValueError(src)
    replay.out=out=replay.out.with_name(replay.out.name+'_recruitment')
    tr=translations()
    print(OUTPUT,out,src,tr['D1437.112']['en'],all_lines,flush=True)
    if not execute:return
    out.mkdir(parents=True)
    shutil.copytree(emu/'runs'/src/'storage',out/'storage')
    raw=archive(1437)
    with Session(bios,OUTPUT,storage=out/'storage') as g:
        replay.game=g
        play=replay.play
        play(*route[0])
        play('list','4+circle 400')
        ram=g.read_memory(0,0x2000000)
        a=ram.find(raw)
        if a<64 or u(raw)!=248 or u(ram,a-44)<len(raw):raise ValueError('recruitment allocation')
        print('Reply allocation',hex(a),len(raw),u(ram,a-44))
        verify(g,963,[10,11,19,35,36,37,38,58])
        play('brief','4+circle 120')
        play('low','4+circle 110 4+circle 170')
        play('available','4+right 22 '*4)
        state=out/'available.p2s'
        g.save_state(state)
        def check(i):
            key=f'D1437.{i:03}'
            for j,s in enumerate(tr[key]['en'].split('\n')):
                if s:
                    got=g.read_memory(0xef3300+96*j,34).split(b'\0')[0]
                    if got!=s.encode():raise ValueError((i,j,s,got))
        play('invite','4+circle 70')
        check(112)
        play('joined','4+circle 110')
        g.save_state(out/'joined.p2s')
        play('again','4+circle 80')
        g.load_state(out/'joined.p2s')
        play('selected','4+left 35 4+circle 90')
        play('remove','4+circle 110')
        if not all_lines:return
        for i in range(248):
            g.load_state(state)
            addr=a+4*(i+1)
            g.write_memory(a+4*113,raw[4*i+4:4*i+8])
            g.step(4,['circle'])
            g.step(27,[])
            if i in (0,40,79,94,115,158,161,211,247):
                g.step(48,[])[0].save(out/f'probe{i:03}.png')
            check(i)
            if i%40==0:print(i,hex(addr),flush=True)
        print('All 248 replies matched')
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('save_run')
    parser.add_argument('--run',action='store_true')
    parser.add_argument('--all',action='store_true')
    args=parser.parse_args()
    run(args.save_run,args.run,args.all)
