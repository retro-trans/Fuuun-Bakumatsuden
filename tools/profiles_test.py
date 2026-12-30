"""Check Profiles from a cold load of a private copy of the Chapter 1 card."""
import argparse,re,shutil
import replay
from replay import Session,bios,OUTPUT,emu,u,archive,translations
from hq_test import route
from profiles import meta,TEAMS,STYLES

def run(src,execute,all_pages):
    if not re.fullmatch(r'en_\d{8}_\d{6}',src):raise ValueError(src)
    replay.out=out=replay.out.with_name(replay.out.name+'_profiles')
    tr=translations()
    print(OUTPUT,out,src,tr['D1434.032']['en'],all_pages,flush=True)
    if not execute:return
    out.mkdir(parents=True)
    shutil.copytree(emu/'runs'/src/'storage',out/'storage')
    raw=archive(1434)
    with Session(bios,OUTPUT,storage=out/'storage') as g:
        replay.game=g
        play=replay.play
        play(*route[0])
        play('list','4+down 24 '*3+'4+circle 320 4+circle 280')
        ram=g.read_memory(0,0x2000000)
        a=ram.find(raw)
        if a<64 or u(raw)!=912 or u(ram,a-60)<len(raw):raise ValueError(('profile allocation',a))
        print('Profile allocation',hex(a),len(raw),u(ram,a-60),flush=True)
        state=out/'list.p2s'
        g.save_state(state)
        play('arimura','4+down 24 '*4+'4+circle 125')
        play('end','180+down')
        play('return','4+cross 165')
        if not all_pages:return
        g.load_state(state)
        g.write_memory(0x48df95,b'\x01'*114)
        play('complete','4+cross 210 4+circle 240')
        play('first','4+circle 120')
        order=[u(g.read_memory(0x49b534+4*j,4))-1 for j in range(114)]
        if sorted(order)!=list(range(114)):raise ValueError(('Profile order',order))
        g.save_state(out/'first.p2s')
        count=0
        for pos,i in enumerate(order):
            if pos:
                g.step(4,['right'])
                pic=g.step(85,[])[0]
                if i in (1,11,38,43,49,66,72,111,112,113):pic.save(out/f'bio{i:03}.png')
            head=g.read_memory(0xef2d00,96*19)
            def line(k):return head[96*k:96*k+96].split(b'\0')[0]
            addr,n,_,t,s=meta(i)
            teams=[b'Shinsengumi',b'Mibu Roshigumi'] if t==17 else [TEAMS[t].encode()]
            title=next((k for k in range(9,16) if line(k+2) in teams and
                        (n in (1,2) or line(k)==tr[f'E{addr+14:06X}']['en'].encode())),None)
            if title is None:raise ValueError((i,[line(k) for k in range(8,19)]))
            if s!=-1:assert line(title+3)==STYLES[s].encode(),(i,line(title+3))
            for k in range(8):
                key=f'D1434.{i*8+k:03}'
                if key not in tr:continue
                expected=tr[key]['en'].encode().split(b'\n')[:-1]
                if k<3:
                    got=[line(5*k+j) for j in range(len(expected))]
                    if got!=expected:raise ValueError((key,expected,got))
                else:
                    for attempt in range(12):
                        g.step(10,['down'])
                        buf=g.read_memory(0xef2be0,96*4)
                        got=[buf[96*j:96*j+96].split(b'\0')[0] for j in range(len(expected))]
                        if got==expected:break
                    else:raise ValueError((key,expected,got))
                count+=1
            if i in (11,43,49,72,111,112,113):g.step(250,['down'])[0].save(out/f'end{i:03}.png')
            if i%10==0:print(i,count,flush=True)
        assert count==356
        print('All 114 profiles and 356 pages matched')
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('save_run')
    parser.add_argument('--run',action='store_true')
    parser.add_argument('--all',action='store_true')
    args=parser.parse_args()
    run(args.save_run,args.run,args.all)
