"""Use a private copy of the Easy Chapter 1 card to exercise the slot renderer."""
import argparse,re,shutil
from replay import Session,bios,emu,OUTPUT,out,translations
from records import cstr,elf
from hq_test import route

def test(save_run,execute):
    if not re.fullmatch(r'en_\d{8}_\d{6}',save_run):raise ValueError(save_run)
    origin=emu/'runs'/save_run/'storage'
    dest=out.with_name(out.name+'_slots')
    print(OUTPUT,dest,origin,translations()['E393730']['en'],flush=True)
    if not execute:return
    dest.mkdir(parents=True)
    shutil.copytree(origin,dest/'storage')
    with Session(bios,OUTPUT,storage=dest/'storage') as g:
        def play(s,name=None):
            for part in s.split():
                frames,*buttons=part.split('+')
                pic=g.step(int(frames),buttons)[0]
            if name:pic.save(dest/(name+'.png'))
        def stop(pc,frames):
            g.set_breakpoint(pc)
            hit=g.run_until_breakpoint(max_frames=frames)
            g.clear_breakpoints()
            if hit['reason']!='breakpoint':raise ValueError((hex(pc),hit))
            return {k:v&0xffffffff for k,v in g.get_registers().items()}
        play(route[0][1].split(' 5+circle 350')[0]+' 5+circle')
        r=stop(0x25cdc0,350)
        if r['s0']!=0:raise ValueError('Slot one expected')
        slot,buf=r['s1'],r['s2']
        saved=g.read_memory(slot,32)
        print('Slot and display buffers',hex(slot),hex(buf),saved.hex(),flush=True)
        state=dest/'before.p2s'
        g.save_state(state)
        custom='ＡＢＣＤ'.encode('cp932')
        for label,n,day,level in [('zero',2,0,0),('long',1,101,1),('custom',0,12,0),
                                  ('first',3,12,0),('last',4,12,0),('both',5,12,0),('normal',1,1,1)]:
            g.load_state(state)
            if label!='normal':
                g.write_memory(slot,bytes([level]))
                g.write_memory(slot+8,day.to_bytes(4,'little'))
                if n==2:g.write_memory(slot+12,g.read_memory(0x331044,20))
                if not n:g.write_memory(slot+22,g.read_memory(0x33104e,10))
                if n in (3,5):g.write_memory(slot+22,custom.ljust(10,b'\0'))
                if n in (4,5):g.write_memory(slot+12,custom.ljust(10,b'\0'))
            before=g.read_memory(slot,32)
            stop(0x25cf60,4)
            b=g.read_memory(buf,68)
            name,diff,line=[b[i:j].split(b'\0')[0].rstrip() for i,j in [(0,25),(25,39),(39,64)]]
            expected=[b'Miyamoto Kojiro',b'Miyamoto Sosuke',b'Akizuki Kojiro',
                      b'Miyamoto '+custom,custom+b' Sosuke',custom+b' '+custom][n]
            print(label,name,diff,line,flush=True)
            if name!=b'No. 1 '+expected or diff!=[b'Normal',b'Easy'][level]:raise ValueError(b)
            if line!=b'Restoration Ch. 1'+(f' Day {min(day,99)}'.encode() if day else b''):raise ValueError(b)
            if any(b'\0' not in b[i:j] for i,j in [(0,25),(25,39),(39,64)]) or b[64:]!=bytes(4):raise ValueError(b)
            if g.read_memory(slot,32)!=before:raise ValueError('Changed character data')
            play('170',label)
        play('5+circle 55 5+circle 600','estate')
        play('4+down 24 4+down 24 4+circle')
        r=stop(0x23079c,240)
        if not g.read_memory(r['sp']+0x40,24).startswith(b'Miyamoto Sosuke\0'):
            raise ValueError('Status portrait name')
        play('150','status')
        play('4+down 24 4+circle 210','allies')
        play('4+down 12 4+down 12 4+down 12 4+down 55','longally')
        if not g.read_memory(0x49b7e0+400,32).startswith(b'Mochizuki K.\0'):raise ValueError('Ally alias')
        print('Passed slot and Status checks')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('save_run')
    p.add_argument('--run',action='store_true')
    args=p.parse_args()
    test(args.save_run,args.run)
