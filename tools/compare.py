"""Replay a pad log on the source or localized image with a new local card."""
import argparse
import time
import re
from replay import Session,bios,emu,OUTPUT,archive
from disc import ISO,u
parser=argparse.ArgumentParser()
parser.add_argument('route',type=str)
parser.add_argument('--run',action='store_true')
parser.add_argument('--original',action='store_true')
parser.add_argument('--chapter',action='store_true',help='Check D1320 during easy-route.txt and cold boot the resulting save')
opt=parser.parse_args()
steps=[s[5:].strip() for s in open(opt.route) if s.startswith('step ')]
if not steps or any(not re.fullmatch(r'[a-z0-9 +]+',s) for s in steps):raise ValueError('Invalid pad log')
image=ISO if opt.original else OUTPUT
out=emu/'runs'/time.strftime(('jp' if opt.original else 'en')+'_%Y%m%d_%H%M%S')
print(image,out,len(steps),steps[0],steps[-1],flush=True)
if opt.run:
    out.mkdir(parents=True)
    def run(lines,prefix):
        for i,line in enumerate(lines):
            for arg in line.split():
                n,*btn=arg.split('+')
                pic,_,_=pad.step(int(n),btn)
            if pic:pic.save(out/f'{prefix}{i:04}.png')
            if opt.chapter and not prefix and i in (21,22):
                pad.save_state(out/('postfight.p2s' if i==21 else 'results.p2s'))
            if opt.chapter and not prefix and i==24:
                d=archive(1320)
                ram=pad.read_memory(0,0x2000000)
                size=u(d)
                base=ram.find(d[size:])-size
                if base<0:raise ValueError('D1320 missing or changed')
                for pos in range(0,size,4):
                    if u(ram,base+pos)!=base+u(d,pos):raise ValueError(('D1320 pointer',pos))
                print('D1320 intact',hex(base),size//4)
            print(i,flush=True)
    with Session(bios,image,storage=out/'storage') as pad:
        run(steps,'')
    if opt.chapter:
        with Session(bios,image,storage=out/'storage') as pad:
            run(['520 510 550 5+start 210 4+start 80 5+circle 280','5+start 90 5+circle 250',
                 '5+circle 350','5+circle 55','5+circle 600'],'reload_')
