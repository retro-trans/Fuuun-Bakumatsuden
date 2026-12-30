"""Scroll the six gallery pages with temporary movie flags on a private checkpoint."""
from replay import Session,emu,OUTPUT,VERSION,bios,archive,translations
from tim2 import pictures
from archive_extras import THUMBS
import argparse,re,time

def test(run,execute):
    prefix='v'+VERSION.replace('.','')+'_'
    if not re.fullmatch(prefix+r'\d{8}_\d{6}_hq',run):raise ValueError(run)
    checkpoint=emu/'runs'/run/'movies.p2s'
    out=emu/'runs'/time.strftime(prefix+'%Y%m%d_%H%M%S_thumbs')
    data=archive(1164)
    print(checkpoint,out,len(data),list(THUMBS))
    if not execute:return
    out.mkdir(parents=True)
    with Session(bios,OUTPUT) as g:
        g.load_state(checkpoint)
        flags=0x48e02e
        before=g.read_memory(flags,33)
        print('original movie flags',before.hex())
        if not before.startswith(b'\x01\x01\x01') or max(before)>1:raise ValueError('Wrong gallery')
        tr=translations()
        for i in range(33):
            a=0x36c6a0+64*i
            assert g.read_memory(a,64).split(b'\0')[0]==tr[f'E{a:06X}']['en'].encode()
        g.write_memory(flags,bytes([1])*33)
        ram=g.read_memory(0,0x2000000)
        loaded=[]
        for j,(_,w,h,t,o,n,pal,c) in enumerate(pictures(data)):
            if j in THUMBS and data[o:o+n] in ram:loaded.append(j)
        print('resident thumbnails',loaded,flush=True)
        for page in range(6):
            if page:g.step(4,['r1'])
            g.step(74,[])[0].save(out/f'page{page+1}.png')
        g.step(4,['r1'])
        g.step(90,[])[0].save(out/'wrap.png')
        assert g.read_memory(flags,33)==bytes([1])*33
        print('Compared all 33 movie names')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('run_id')
    p.add_argument('--run',action='store_true')
    args=p.parse_args()
    test(args.run_id,args.run)
