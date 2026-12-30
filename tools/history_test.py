"""Scroll history pages in an isolated session, exposing locked rows in RAM only."""
from replay import Session,bios,emu,OUTPUT,VERSION,archive,translations
from history import branches
from records import DELTA,elf,u
import re,argparse,time

def probe(run,execute):
    prefix='v'+VERSION.replace('.','')+'_'
    if not re.fullmatch(prefix+r'[0-9]{8}_[0-9]{6}_hq',run):raise ValueError(run)
    checkpoint=emu/'runs'/run/'timeline.p2s'
    out=emu/'runs'/time.strftime(prefix+'%Y%m%d_%H%M%S_history')
    tr=translations()
    get=lambda addr:tr[f'E{addr:06X}']['en']
    print(checkpoint,out,get(0x36aca8),get(0x36c630),branches(16))
    if not execute:return
    data=archive(1433)
    out.mkdir(parents=True)
    with Session(bios,OUTPUT) as g:
        g.load_state(checkpoint)
        ram=g.read_memory(0,0x2000000)
        base=ram.find(data)
        if base<0 or u(data)!=117:raise ValueError('Timeline source not loaded')
        print('history',hex(base))
        flags=bytearray(g.read_memory(0x48e007,39))
        for i in range(39):
            flags[i]|=1
            for j,k in enumerate(branches(i)):
                if k:flags[i]|=2<<j
        g.write_memory(0x48e007,bytes(flags))
        def step(button,n=25):
            g.step(4,[button])
            return g.step(n,[])[0]
        def line(a):return g.read_memory(a,96).split(b'\0')[0]
        for i in range(39):
            a=0x36ac60+i*172
            title=get(a+72)
            date=get(0x394970)%(u(elf,a-DELTA),get(a+4),u(elf,a-DELTA+68))
            if i:step('down')
            if i in (1,16,38):
                pic=g.step(20,[])[0]
                pic.save(out/f'list{i:02}.png')
            pic=step('circle',65)
            if i in (0,4,16,18,32,38):pic.save(out/f'event{i:02}.png')
            for a0,s in ((0xef2be0,title),(0xef2c40,date)):
                if line(a0)!=s.encode():raise ValueError((i,hex(a0),s,line(a0)))
            lines=[tr.get(f'D1433.{k:03}',{}).get('en','').splitlines() for k in range(i*3,i*3+3)]
            total=sum(map(len,lines))
            links=[]
            for address,k in zip([0x3949b0,0x394990],branches(i)):
                if k:links.append((get(address)%get(0x36a860+64*k)).rstrip('\n'))
            lines[(total+len(links)-1)//8].extend(links)
            for p,layer in enumerate(lines):
                assert len(layer)<=8,(i,p)
                for j,s in enumerate(layer):
                    addr=0xef2d00+96*(9*p+j)
                    value=line(addr)
                    if value!=s.encode():raise ValueError((i,p,j,s,value))
            print(i,title,total,'lines',len(links),'links',flush=True)
            if i in (0,4,16,18,32,38):
                g.step(320,['down'])[0].save(out/f'end{i:02}.png')
            step('cross',55)
        assert g.read_memory(base,len(data))==data
        print('Verified 39 timeline entries')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('run')
    p.add_argument('--run',action='store_true',dest='execute')
    args=p.parse_args()
    probe(args.run,args.execute)
