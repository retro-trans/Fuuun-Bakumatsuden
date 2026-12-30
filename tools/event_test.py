"""Follow event graphic requests from the normal Ko-Chiba Dojo route."""
import argparse,re,struct
from replay import Session,emu,OUTPUT,VERSION,bios,archive,out,translations
from tim2 import pictures
from records import u
from event_art import PICTURES
import event_names

def compare(g,k,expected,base,pics):
    i,target,name,team=expected
    for j,text in [(0,team),(1,name),(3,team),(4,name)]:
        _,w,h,t,o,n,pal,c=pics[j]
        plane=event_names.plane(text,h)
        live=g.read_memory(base+o,n)
        if live!=plane:
            diff=next(x for x in range(n) if live[x]!=plane[x])
            raise ValueError((k,i,target,name,team,j,hex(base+o),diff,sum(live),sum(plane)))

def check_all(g,checkpoint,base,pics,folder,rows):
    g.set_breakpoint(0x17ebc8)
    failed=[]
    for k,row in rows.items():
        g.load_state(checkpoint)
        g.write_memory(0x2a3124+54*8,struct.pack('<I',row[1]))
        hit=g.run_until_breakpoint(max_frames=3)
        if hit['reason']!='breakpoint':raise ValueError(hit)
        try:compare(g,k,row,base,pics)
        except ValueError as err:
            print('Mismatch',err,flush=True)
            failed.append(k)
            if len(failed)>10:raise
        if row[2]=='Katsushika Kamenoshin' or k==36:
            g.step(70,[])[0].save(folder/f'target{k}.png')
        if k%30==0:print(k,row,flush=True)
    g.clear_breakpoints()
    if failed:raise ValueError(failed)
    print('Checked',len(rows),'target rows on the dojo panel',flush=True)

def run(src,execute,index,all_names=False):
    if not re.fullmatch('v'+VERSION.replace('.','')+r'_\d{8}_\d{6}_legends',src):raise ValueError(src)
    folder=out.with_name(out.name+'_events')
    state=emu/'runs'/src/'before_dojo.p2s'
    rows=event_names.check(translations())
    if all_names and index!=54:raise ValueError('Use --index 54 for all targets')
    print(OUTPUT,state,folder,index,all_names,len(rows),flush=True)
    if not execute:return
    folder.mkdir(parents=True)
    with Session(bios,OUTPUT) as g:
        g.load_state(state)
        g.step(4,['circle'])
        g.step(5,[])
        target=12 if index is None or index<36 else 54
        for pc in [0x17de00,0x17de40,0x17fed0,0x17fe40,0x17ebc8]:
            g.set_breakpoint(pc)
        current=0
        checked=False
        for step in range(30):
            hit=g.run_until_breakpoint(max_frames=600)
            if hit['reason']!='breakpoint':
                print('No request',hit,flush=True)
                if step>12:raise ValueError('No request')
                continue
            r={k:v&0xffffffff for k,v in g.get_registers().items()}
            pc=r['pc']
            if pc==0x17de00 and r['a1']==target and index is not None and index!=target:
                if u(g.read_memory(r['s0']+4,4))!=target:raise ValueError('Unexpected command')
                # Change the event before the request is made, keeping the animation timing.
                g.write_memory(r['s0']+4,struct.pack('<I',index))
                # The current request already has its index in a1. Replace that table
                # slot too so it queues the same asset the script will look up later.
                g.write_memory(0x2a3120+target*8,g.read_memory(0x2a3120+index*8,8))
            if pc in (0x17de00,0x17de40):
                k=r['a1']
                current=u(g.read_memory(0x2a3120+8*k,4))
                print(hex(pc),hex(r['s0']),k,current,flush=True)
                if pc==0x17de40 and k==54 and all_names:g.save_state(folder/'before_target.p2s')
            if pc in (0x17fed0,0x17fe40):
                print(hex(pc),r['a1'],[g.read_memory(r[name],30).split(b'\0')[0] for name in (['a2','a3'] if pc==0x17fed0 else ['a2'])],flush=True)
            g.step_instruction()
            if pc!=0x17ebc8 or k!=(index if index is not None else target):continue
            d=archive(current)
            ram=g.read_memory(0,0x2000000)
            for j,(_,w,h,t,o,n,pal,c) in enumerate(pictures(d)):
                if (current,j) in PICTURES:
                    pos=ram.find(d[o:o+n])
                    print('resident',current,j,hex(pos),flush=True)
                    if pos<0:raise ValueError((current,j))
            g.clear_breakpoints()
            if k in rows:
                pics=list(pictures(d))
                o,n=pics[2][4:6]
                anchor=ram.find(d[o:o+n])
                if anchor<0:raise ValueError('No nameplate base')
                base=anchor-o
                print('panel',hex(base),rows[k],flush=True)
                if current in (1386,1387) or ram[base+pics[7][4]:base+pics[7][4]+pics[7][5]]==d[pics[7][4]:pics[7][4]+pics[7][5]]:
                    compare(g,k,rows[k],base,pics)
                else:raise ValueError('Wrong panel')
            for frame in range(10,341 if target==54 else 151,10):
                g.step(10,[])[0].save(folder/f'{current}-{frame}.png')
            checked=True
            if all_names:check_all(g,folder/'before_target.p2s',base,pics,folder,rows)
            break
        if not checked:raise ValueError('No image')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('src')
    p.add_argument('--index',type=int,choices=range(208))
    p.add_argument('--all',action='store_true')
    p.add_argument('--run',action='store_true')
    args=p.parse_args()
    run(args.src,args.run,args.index,args.all)
