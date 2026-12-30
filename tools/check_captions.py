"""Check movie cue pixels on a new private boot. Only the requested movie ID is substituted."""
import sys,time
import numpy as np
from replay import OUTPUT,VERSION,translations,emu,Session,bios,route
from disc import files,u
from captions import compile_pack,SIZE
from pss import INDEX,PATHS

def check_pixels(game,base,pack,lines):
    frame=u(game.read_memory(base+0x10,4))
    address,stride,count,slot=np.frombuffer(game.read_memory(base+0xe0,16),'<u4').tolist()
    assert stride==640*448*4 and count==5 and slot<count
    buf=game.read_memory(address+stride*slot,stride)
    actual=np.frombuffer(buf,'<u4').reshape(40,448,16).transpose(1,0,2).reshape(448,640)
    palette=np.frombuffer(pack,'<u4',4,300)
    for key,c in lines:
        for line in c['lines']:
            x,y=line['x'],line['y']
            for ch in pack[line['offset']:].split(b'\0',1)[0]:
                start=320+96*(ch-32)
                rows=np.frombuffer(pack,'<u4',20,start)
                ink=(rows[:,None]>>(np.arange(16)*2))&3
                region=actual[y:y+20,x:x+16]
                if not np.array_equal(region[ink>0],palette[ink[ink>0]]):
                    raise ValueError((key,frame,x,y,chr(ch)))
                x+=pack[start+80]
    return frame

def main():
    pack,cues=compile_pack(translations())
    out=emu/'runs'/time.strftime('v'+VERSION.replace('.','')+'_%Y%m%d_%H%M%S_movies')
    names=sorted({c['movie'] for c in cues.values()})
    if '--endings' in sys.argv:names=[n for n in names if not n.startswith('J_')]
    if '--movie' in sys.argv:names=[sys.argv[sys.argv.index('--movie')+1]]
    print(OUTPUT,out,names,len(cues),next(iter(cues.items())),flush=True)
    if '--run' not in sys.argv:return
    out.mkdir(parents=True)
    with Session(bios,OUTPUT) as game:
        read=game.read_memory
        def advance(n):
            while n>600:
                game.step(600,[])
                n-=600
            return game.step(n,[])[0]
        for label,steps in route[:4]:
            for arg in steps.split():
                n,*btn=arg.split('+')
                game.step(int(n),btn)
        state=out/'before.p2s'
        game.save_state(state)
        toc=u(read(0x39da48,4))+16
        assert u(read(toc+427*20,4))*2048==files[PATHS['OP']][0]
        for name in ['OP']+names:
            if name!='OP':
                game.load_state(state)
                i,=[j for j in range(427,461) if u(read(toc+j*20,4))*2048==files[PATHS[name]][0]]
                game.write_memory(toc+427*20,read(toc+i*20,12))
            game.set_breakpoint(0x14f690)
            def stop(n):
                status=game.run_until_breakpoint(n)
                assert status['reason']=='breakpoint',status
            stop(480)
            base=u(read(0x39da4c,4))
            assert u(read(base+0x160,4))*2048==files[PATHS[name]][0]
            assert read((base+0x24f)&~63,SIZE)==pack
            assert u(read(base+0x10,4))==0
            print(name,'at',hex(base),'pack matches',flush=True)
            if name=='OP':
                game.clear_breakpoints()
                game.step(320,[])[0].save(out/'opening.png')
                game.step(6,['start'])
                game.step(230,[])[0].save(out/'title.png')
                continue
            desired={k:c for k,c in cues.items() if c['movie']==name}
            target=sorted({(c['start']+c['end'])//2 for c in desired.values()})
            checked=set()
            frame=0
            for t in target:
                if t-frame>20:
                    game.clear_breakpoints()
                    advance(2*(t-frame-10))
                    game.set_breakpoint(0x14f690)
                    stop(40)
                    frame=u(read(base+0x10,4))
                    assert 0<=frame<=t+5,(frame,t)
                while frame<t:
                    stop(40)
                    f=u(read(base+0x10,4))
                    assert f==frame+1,(frame,f)
                    frame=f
                active=[(k,c) for k,c in desired.items() if c['start']<=frame<c['end']]
                assert check_pixels(game,base,pack,active)==frame
                checked.update(k for k,c in active)
                game.clear_breakpoints()
                pic=game.step(14,[])[0]
                pic.save(out/f'{name}-{frame:04}.png')
                print(name,frame,*(k for k,c in active),flush=True)
                game.set_breakpoint(0x14f690)
                stop(40)
                frame=u(read(base+0x10,4))
            assert checked==set(desired),set(desired)-checked
            game.clear_breakpoints()
            advance(2*(INDEX[PATHS[name]]['frames']-frame)+245).save(out/f'{name}-end.png')
            print(name,'verified',len(checked),'cues',flush=True)

if __name__=='__main__':main()
