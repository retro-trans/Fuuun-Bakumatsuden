"""Exercise the shared message renderer in an isolated boot of the opening battle."""
import argparse,re
import replay
from replay import Session,bios,OUTPUT,emu,u,translations
from field_text import source_rows,verify,DELTA
from disc import elf
from records import cstr
SAMPLES=(0,147,215,221,501,534,543,559,563,573,1200,1222,1532,2240,2862,3041,3058,3314,3614,3701,4303,4642,5714,5854,5885,5900)
def run(src,execute,all_lines):
    if not re.fullmatch('v'+replay.VERSION.replace('.','')+r'_\d{8}_\d{6}',src):raise ValueError(src)
    out=replay.out.with_name(replay.out.name+'_field')
    tr=translations()
    rows=[r for r in source_rows() if r['status']=='pending']
    print(OUTPUT,out,src,len(rows),tr[rows[0]['id']]['en'],flush=True)
    if not execute:return
    out.mkdir(parents=True)
    with Session(bios,OUTPUT) as g:
        g.load_state(emu/'runs'/src/'after_lines.p2s')
        for n in (600,600,470):g.step(n,[])
        game=g.read_memory(DELTA,len(elf))
        verify(game,tr)
        # Snapshot the lookup before its delay-slot load. No code is patched.
        g.set_watchpoint(0x33edd0,4,access='read')
        hit=g.run_until_breakpoint(max_frames=400)
        g.clear_breakpoints()
        regs=g.get_registers()
        if hit['reason']!='watchpoint' or regs['a0']&0xffffffff!=1200 or regs['pc']&0xffffffff!=0x1c0998:
            raise ValueError((hit,hex(regs['a0']),hex(regs['pc'])))
        state=out/'lookup.p2s'
        g.save_state(state)
        g.step(35,[])[0].save(out/'normal.png')
        tested=0
        pcs=set()
        for r in rows:
            n=r['number']
            if not all_lines and n not in SAMPLES:continue
            key=r['id']
            expected=tr[key]['en'].encode()
            a=u(game,r['ptr']-DELTA)
            if cstr(game,a)!=expected:raise ValueError(key)
            g.load_state(state)
            # Keep the live speaker, point the one in-flight lookup at each
            # genuine English address and check the renderer reads its end.
            g.write_memory(0x33edd0,game[r['ptr']-DELTA:r['ptr']-DELTA+4])
            last=a+len(expected)-1
            g.set_watchpoint(last,1,access='read')
            hit=g.run_until_breakpoint(max_frames=3)
            g.clear_breakpoints()
            if hit['reason']!='watchpoint':raise ValueError((key,hex(last),hit))
            pcs.add(hex(g.get_registers()['pc']))
            if n in SAMPLES:
                g.step(35,[])[0].save(out/f'preview{n:04}.png')
            tested+=1
            if tested%80==1:print(tested,key,pcs,flush=True)
        print('Read through the last character of',tested,'messages',pcs)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('story_run')
    p.add_argument('--run',action='store_true')
    p.add_argument('--all',action='store_true')
    opt=p.parse_args()
    run(opt.story_run,opt.run,opt.all)
