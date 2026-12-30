"""Disposable RAM probes for all D1438 scrolls. No card, input image stays read only."""
import argparse,time
from replay import Session,bios,emu,OUTPUT,VERSION,route,archive,check_scroll
from build import translations
from disc import u
from records import split

def probe(events,run):
    out=emu/'runs'/time.strftime('v'+VERSION.replace('.','')+'_%Y%m%d_%H%M%S_scrolls')
    if not all(0<=i<=50 for i in events):raise ValueError(events)
    approved=translations()
    groups=[[approved.get(f'D1438.{k:03}',{}).get('en','') for k in (2*i,2*i+1)] for i in events]
    assert all(p[0] for p in groups)
    print(OUTPUT,out,len(groups),events[0],groups[0][0][:65],events[-1],groups[-1][-1][-50:])
    if not run:return
    data=archive(1438)
    offsets=[u(data,i*4+4) for i in range(102)]
    assert all(z['jp']==approved.get(z['id'],{}).get('en','') for z in split(1438,data))
    out.mkdir(parents=True)
    checkpoint=out/'lookup.p2s'
    with Session(bios,OUTPUT) as g:
        for _,steps in route[:6]+[('select','4+down 30 4+circle 350 270 4+circle 210 4+circle 60')]:
            for arg in steps.split():
                frames,*btn=arg.split('+')
                g.step(int(frames),btn)
        g.set_breakpoint(0x275f94)
        try:
            status=g.run_until_breakpoint(350)
            print(status)
            regs=g.get_registers()
            assert regs['pc']==0x275f94
            obj=regs['s0']&0xffffffff
            base=regs['a0']&0xffffffff
            assert g.read_memory(base,len(data))==data
            print('Object',hex(obj),'table',hex(base),'lookup',hex(offsets[0]))
        finally:g.clear_breakpoints()
        g.save_state(checkpoint)
        for j,(i,pages) in enumerate(zip(events,groups,strict=True)):
            if j:g.load_state(checkpoint)
            if g.read_memory(base,12)!=data[:12]:raise ValueError('Unexpected state')
            # Only the selected pair changes. Lookup, allocation and rendering are native.
            g.write_memory(base+4,data[4+i*8:12+i*8])
            g.step(5,[])
            travel=check_scroll(g,pages,obj)
            print('event',i,'lines',[p.count('\n') for p in pages],'travel',travel,flush=True)
            with (out/'checked.txt').open('a') as f:print(i,travel,file=f)
            if i in (0,3,12,29,39,50):
                for capture in range(2):
                    g.step(580,[])
                    pic,_,_=g.step(600,[])
                    pic.save(out/f'event{i:02}_{capture}.png')
    print('Passed',len(groups),'event pairs')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('events',nargs='*',type=int,default=None)
    p.add_argument('--run',action='store_true')
    args=p.parse_args()
    probe(args.events or list(range(51)),args.run)
