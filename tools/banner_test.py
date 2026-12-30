"""Test combat banners in a disposable solo battle state. No save or disc writes."""
import argparse,struct,re
import replay
from replay import emu,OUTPUT,VERSION,bios,Session,archive
from tim2 import pictures
from disc import u
import banners

def run(args):
    if not re.fullmatch('v'+VERSION.replace('.','')+r'_\d{8}_\d{6}_trials',args.run_name):
        raise ValueError(args.run_name)
    src=emu/'runs'/args.run_name/'battle.p2s'
    samples=(0,16,25,36,38,47,49,52,53,54,55)
    moves=list(range(56)) if args.all else samples
    folder=replay.out.with_name(replay.out.name+'_banners')
    print(OUTPUT,src,folder,moves,flush=True)
    if not args.run:return
    folder.mkdir(parents=True)
    with Session(bios,OUTPUT) as g:
        for idx in moves:
            g.load_state(src)
            member=u(g.read_memory(0x36f6e0+4*idx,4))
            if banners.ORDER[member-1002]!=idx:raise ValueError((idx,member))
            d=archive(member)
            _,w,h,t,o,n,*_=next(pictures(d))
            if g.read_memory(0x48f9b8,6)!=b'\0'*4+b'\xff\xff':raise ValueError('Not idle')
            # Set only the combo display phase and move ID. No teammate
            # slots, game code, or unlock / inventory fields are changed.
            flags=u(g.read_memory(0x48f980,4))
            g.write_memory(0x48f9b8,struct.pack('<IBB',2,idx,0))
            g.write_memory(0x48f980,struct.pack('<I',flags|0x1000))
            g.set_breakpoint(0x234fc8)
            event=g.run_until_breakpoint(max_frames=6)
            g.clear_breakpoints()
            if event['reason']!='breakpoint':raise ValueError(event)
            obj=g.get_registers()['s1']&0xffffffff
            if u(g.read_memory(obj+0x378,4))!=member:raise ValueError(hex(obj))
            # Request the on-screen animation even without a live combo.
            g.write_memory(obj+0x308,struct.pack('<I',1))
            found=False
            for frame in range(10,101,10):
                pic,_,_=g.step(10,[])
                if not found:
                    ram=g.read_memory(0,0x2000000)
                    pos=ram.find(d[o:o+n])
                    if pos>=0:
                        _,_,_,_,small,size,*_=list(pictures(d))[2]
                        offset=pos-o+small
                        if ram[offset:offset+size]!=d[small:small+size]:raise ValueError((member,'group'))
                        found=True
                        print(idx,member,frame,hex(pos),flush=True)
                if not args.all or idx in samples and frame in (30,40,50,60,70,80):
                    pic.save(folder/f'{member}-{frame}.png')
                if args.all and found and (idx not in samples or frame>=80):break
            if not found:raise ValueError((idx,member,'no plane in RAM',g.read_memory(0x48f9b8,24).hex()))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('run_name')
    p.add_argument('--run',action='store_true')
    p.add_argument('--all',action='store_true')
    run(p.parse_args())
