"""Run isolated speaker tests against a matching restoration battle and lookup."""
import argparse,re
import replay,speakers
from replay import emu,Session,bios,OUTPUT,translations,VERSION
from records import cstr,elf
def run(src,field,execute):
    for p,suffix in ((src,''),(field,'_field')):
        if not re.fullmatch('v'+VERSION.replace('.','')+r'_\d{8}_\d{6}'+suffix,p):raise ValueError(p)
    out=replay.out.with_name(replay.out.name+'_speakers')
    tr=translations()
    data,locations=speakers.compile_labels(tr)
    labels={r['number']:tr[r['id']]['en'].encode() for r in speakers.fields() if r['group']=='speaker'}
    print(OUTPUT,out,src,field,labels[157],flush=True)
    if not execute:return
    out.mkdir(parents=True)
    with Session(bios,OUTPUT) as g:
        def snapshot(label,n):
            g.step(n,[])[0].save(out/(label+'.png'))
        g.load_state(emu/'runs'/src/'after_lines.p2s')
        first=speakers.FIRST
        if g.read_memory(first,len(data))!=data:raise ValueError('Wrong source state')
        for i,j in [(65,37),(72,61),(73,157),(204,163)]:
            g.write_memory(first+6*i,data[6*j:6*j+6])
        g.write_memory(speakers.TEAM+24,data[speakers.TEAM-first+34:speakers.TEAM-first+36])
        for n in (600,600,600):g.step(n,[])
        snapshot('gauges',90)
        state=emu/'runs'/field/'lookup.p2s'
        custom='ＡＢＣＤ'.encode('cp932')
        for n,name in [(0,labels[1]),*labels.items(),(-1,b'Miyamoto Kojiro'),
                       (-2,b'Miyamoto '+custom),(-3,custom+b' Sosuke'),(-4,custom+b' '+custom)]:
            g.load_state(state)
            if n==-1:g.write_memory(0x48cbee,cstr(elf,0x33104e).ljust(10,b'\0'))
            if n in (-2,-4):g.write_memory(0x48cbee,custom.ljust(10,b'\0'))
            if n in (-3,-4):g.write_memory(0x48cbe4,custom.ljust(10,b'\0'))
            before=g.read_memory(0x48cbe4,20)
            g.write_memory(0x49a594,max(n,0).to_bytes(4,'little'))
            g.set_breakpoint(0x1c08ac)
            hit=g.run_until_breakpoint(max_frames=3)
            g.clear_breakpoints()
            if hit['reason']!='breakpoint':raise ValueError((n,hit))
            stack=g.get_registers()['sp']&0xffffffff
            actual=g.read_memory(stack+0x40,32).split(b'\0')[0]
            if actual!=name:raise ValueError((n,actual,name))
            if g.read_memory(0x48cbe4,20)!=before:raise ValueError('Player data changed')
            if n in (-4,-3,-2,-1,0,2,13,63,157,268):
                print(n,name,flush=True)
                snapshot('name'+str(n),35)
        print('Checked',len(labels),'fixed speakers, default and edited player')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('story_run')
    p.add_argument('field_run')
    p.add_argument('--run',action='store_true')
    opt=p.parse_args()
    run(opt.story_run,opt.field_run,opt.run)
