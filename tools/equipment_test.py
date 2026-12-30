"""Walk both Status inventory pages in a disposable PCSX2 session."""
from replay import Session,bios,emu,OUTPUT,VERSION,archive,translations,u
from records import equipment_ui
from equipment import CAPACITY
import re,argparse,time

def probe(run,execute):
    prefix='v'+VERSION.replace('.','')+'_'
    if not re.fullmatch(prefix+r'[0-9]{8}_[0-9]{6}_hq',run):raise ValueError(run)
    checkpoint=emu/'runs'/run/'estate.p2s'
    out=emu/'runs'/time.strftime(prefix+'%Y%m%d_%H%M%S_equipment')
    tr=translations()
    print(checkpoint,out,tr['E2B6810']['en'],tr['D1432.069']['en'].splitlines()[-1],flush=True)
    if not execute:return
    data=archive(1432)
    out.mkdir(parents=True)
    with Session(bios,OUTPUT) as g:
        g.load_state(checkpoint)
        g.write_memory(0x48d1f9,bytes([1])*70)
        def step(button,n=30):
            g.step(4,[button])
            return g.step(n,[])[0]
        step('down')
        step('down')
        step('circle',240)
        pic=step('circle',308)
        ram=g.read_memory(0,0x2000000)
        base=ram.find(data)
        if base<0 or u(data)!=71:raise ValueError('Missing item data')
        print('Cards',hex(base),'allocated',u(ram,base-28),flush=True)
        assert u(ram,base-32)==base and u(ram,base-28)==CAPACITY>=len(data)
        for r in equipment_ui():
            field=tr[r['id']]['en'].encode()+b'\0'
            assert ram[r['addr']:r['addr']+len(field)]==field
        for page in range(2):
            if page:pic=step('r1',140)
            # R1 changes pages while retaining the cursor at bottom right.
            for row in range(5):
                y=4-row if page else row
                if row:pic=step('up' if page else 'down',55)
                for k in range(7):
                    left=(y+page)%2
                    x=6-k if left else k
                    i=page*35+y*7+x
                    if k:pic=step('left' if left else 'right',55)
                    pic.save(out/f'item{i:02}.png')
                    info=step('square',63)
                    info.save(out/f'card{i:02}.png')
                    lines=tr[f'D1432.{i:03}']['en'].splitlines()
                    for j,s in enumerate(lines):
                        value=g.read_memory(0xef2be0+96*j,96).split(b'\0')[0]
                        if value!=s.encode():raise ValueError((page,x,y,i,j,s,value))
                    print(i,len(lines),'lines',flush=True)
                    step('cross',50)
        assert g.read_memory(base,len(data))==data
        print('Verified 70 item descriptions and 197 equipment fields')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('run')
    p.add_argument('--run',action='store_true',dest='execute')
    args=p.parse_args()
    probe(args.run,args.execute)
