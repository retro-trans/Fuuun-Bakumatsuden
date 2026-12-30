"""Check each board on a private emulator instance. Never changes a card."""
import argparse,re,struct
import numpy as np
import replay
from replay import emu,VERSION,OUTPUT,bios,Session,translations
from records import u,ROOT,load,elf,DELTA
from boards import titles
from inspect_game import state

def glyph(ram,c):
    font=u(ram,0x39db74)
    f=u(ram,font+40)
    p=f+u(ram,f+4)+(ord(c)-32)*132
    raw=np.frombuffer(ram[p:p+132],'u1').reshape(22,6)
    g=np.rot90(((raw[:,:,None] >> np.arange(0,8,2))&3).reshape(22,24)[:,:11],-1)
    return g

def raster(ram,s):
    a=np.concatenate([glyph(ram,c) if c!=' ' else np.zeros((5,22),dtype=int) for c in s])
    data=np.zeros((160,12),dtype='u1')
    data[:len(a),:11]=a[:,::2]+16*a[:,1::2]
    return data.tobytes()

def run(hq,inn,allies,execute):
    paths=[]
    for name,kind,stem in ((hq,'hq','estate'),(inn,'inn','select'),(allies,'recruitment','available')):
        if not re.fullmatch('v'+VERSION.replace('.','')+r'_\d{8}_\d{6}_'+kind,name):raise ValueError(name)
        paths.append(emu/'runs'/name/(stem+'.p2s'))
    out=replay.out.with_name(replay.out.name+'_boards')
    tr=translations()
    loc=load(ROOT/'work/locations.json')
    rows=list(titles())
    slots=[rows[i]['refs'][0] for i in (4,5,8,10,11)]
    ram=state(paths[1])
    dest=[]
    for p in slots:
        first=ram[u(ram,p):u(ram,p)+32].split(b'\0')[0].decode()
        where=ram.find(raster(ram,first))
        if where<0:raise ValueError(('Original board absent',first))
        dest.append(where)
    print(OUTPUT,out,paths,slots,dest,len(rows),flush=True)
    if not execute:return
    out.mkdir(parents=True)
    with Session(bios,OUTPUT) as g:
        for start in range(0,len(rows),5):
            g.load_state(paths[0])
            batch=rows[start:start+5]
            for p,r in zip(slots,batch):
                g.write_memory(p,struct.pack('<I',loc[r['id']]['address']))
            g.step(4,['circle'])
            pic=g.step(400,[])[0]
            pic.save(out/f'list{start:03}.png')
            for addr,r in zip(dest,batch):
                s=tr[r['id']]['en']
                if g.read_memory(addr,1920)!=raster(ram,s):raise ValueError((r['id'],s,hex(addr)))
            print(start,len(batch),'textures matched',flush=True)
        for n in range(26):
            g.load_state(paths[2])
            if g.read_memory(0x2b2264,1)!=b'\x18':raise ValueError('Unexpected first style')
            g.write_memory(0x2b2264,bytes([n]))
            g.step(4,['circle'])
            pic=g.step(80,[])[0]
            for i,(base,table) in enumerate(((0x2b8b20,0x334310),(0x2b8b00,0x3344c0))):
                ptr=u(elf,table-DELTA+elf[base+n-DELTA]*4)
                expected=tr[f'E{ptr:06X}']['en'].encode()+b'\0'
                if g.read_memory(0xef3120+96*i,len(expected))!=expected:raise ValueError((n,i,expected))
            if n in (5,13,17,19):pic.save(out/f'pair{n:02}.png')
        print('Verified 146 title rasters and 26 style and stance pairs')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('hq','inn','allies'):p.add_argument(k)
    p.add_argument('--run',action='store_true')
    args=p.parse_args()
    run(args.hq,args.inn,args.allies,args.run)
