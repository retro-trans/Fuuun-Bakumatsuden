"""Project-local headless debug console. Does not play sound or use the desktop."""
import sys, os, time, json, traceback, struct, re, shutil
from pathlib import Path
root = Path(__file__).resolve().parents[1]
emu = root/'work/emulator'
sys.path.insert(0,str(emu/'pcsx2/pcsx2-gsrunner'))
from headless import Session
image = Path(sys.argv[1]).resolve(strict=True)
bios = Path(os.getenv('PS2_BIOS',Path.home()/'Documents/PCSX2/bios/scph39001.bin'))
out = emu/'runs'/time.strftime('%Y%m%d_%H%M%S')
states = emu/'states'
def log(s):
    print(s,flush=True)
    if out.exists():
        with (out/'session.txt').open('a',encoding='utf8') as f: print(s,file=f)
storage=emu/'testcard' if '--card' in sys.argv else None
copy_from=None
if '--save-run' in sys.argv:
    run=sys.argv[sys.argv.index('--save-run')+1]
    if storage or not re.fullmatch(r'(en|jp)_\d{8}_\d{6}',run):raise ValueError(run)
    copy_from=emu/'runs'/run/'storage'
    storage=out/'storage'
log(dict(image=str(image),bios=str(bios),out=str(out),headless=True,copy_from=copy_from))
if '--run' not in sys.argv: sys.exit()
out.mkdir(parents=True)
if copy_from:shutil.copytree(copy_from,storage)
with Session(bios,image,storage=storage) as g:
    read=g.read_memory
    def regs():
        r=g.get_registers()
        print({k:hex(v&0xffffffff) for k,v in r.items() if v})
    def watch(addr,n=1):
        g.set_watchpoint(addr,n,access='read')
        try: log(g.run_until_breakpoint(max_frames=3)); regs()
        finally: g.clear_breakpoints()
    log('ready')
    for i,line in enumerate(sys.stdin):
        try:
            line=line.strip()
            if not line:continue
            log(line)
            op,*args=line.split()
            if op=='quit':break
            if op=='step':
                for arg in args:
                    n,*btn=arg.split('+')
                    pic,_,_=g.step(int(n),btn)
                if pic:
                    path=out/f'{i:04}.png'
                    pic.save(path)
                    log('PNG '+str(path))
            elif op=='save':
                path=states/(args[0]+'.p2s')
                if path.exists():raise FileExistsError(path)
                g.save_state(path)
            elif op=='load':g.load_state(states/(args[0]+'.p2s'))
            elif op=='watch': watch(int(args[0],0))
            elif op=='reset':g.clear_breakpoints()
            elif op=='status':log(g.status())
            elif op=='py':exec(line[3:])
            else:print('step N[+button] ... | save/load name | watch address | status | reset | py ... | quit')
        except Exception:traceback.print_exc()
        log('done')
