"""Cold boot into the dojo, turn every help page and start a lesson."""
from replay import Session,bios,emu,OUTPUT,VERSION,archive,translations,u
from training import FIRST,END
from records import training_ui
from hq_test import verify
import argparse,time

def probe(execute):
    out=emu/'runs'/time.strftime('v'+VERSION.replace('.','')+'_%Y%m%d_%H%M%S_training')
    tr=translations()
    print(OUTPUT,out,tr['E374CC0']['en'],tr['M343838']['en'],flush=True)
    if not execute:return
    data=archive(1435)
    out.mkdir(parents=True)
    with Session(bios,OUTPUT) as g:
        def play(name,steps):
            for arg in steps.split():
                count,*buttons=arg.split('+')
                pic=g.step(int(count),buttons)[0]
            if name:pic.save(out/(name+'.png'))
        play('training','470 4+circle 90 4+left 16 5+circle 540 260 410 5+start 210 4+start 80 4+down 30 4+down 30 4+circle 350 270')
        g.save_state(out/'training.p2s')
        ram=g.read_memory(0,0x2000000)
        base=ram.find(data)
        if base<0 or u(data)!=144:raise ValueError('Manual not found')
        print('Manual',hex(base),len(data),flush=True)
        for ref in range(FIRST,END,4):
            s=tr[f'M{ref:06X}']['en'].encode()+b'\0'
            a=u(ram,ref)
            if ram[a:a+len(s)]!=s:raise ValueError((ref,s))
        for r in training_ui():
            s=tr[r['id']]['en'].encode()+b'\0'
            for a in [u(ram,p) for p in r['refs']] or [r['addr']]:
                assert ram[a:a+len(s)]==s
        verify(g,984,[13,19,24])
        verify(g,997,[12,14,15,16,17,18,19])
        count=0
        for i in range(18):
            if i:play(None,'4+down 35')
            play(f'page{8*i:03}','4+circle 85')
            for j in range(8):
                k=8*i+j
                row=tr.get(f'D1435.{k:03}')
                if not row:break
                if j:play(f'page{k:03}','4+left 60')
                expected=row['en'].replace('%%','%').splitlines()
                block=g.read_memory(0xef2d00,96*11)
                for n,line in enumerate(expected):
                    got=block[96*n:96*n+79].split(b'\0')[0]
                    if got!=line.encode():raise ValueError((i,j,k,n,line,got))
                count+=1
            print(i,count,flush=True)
            play(None,'4+cross 65')
        assert count==45 and g.read_memory(base,len(data))==data
        print('Verified all 45 pages and 193 lesson pointers',flush=True)
        g.load_state(out/'training.p2s')
        play('lesson','4+circle 90 4+circle 260')
        play('sheathed','4+circle 105')
        play('control','4+circle 85')
        play('draw','4+circle 90')
        for i in range(16):
            g.load_state(out/'training.p2s')
            play('practice' if not i else f'practice{i:02}',
                 '4+down 35 '*i+'4+circle 90 4+down 50 4+circle 175')
            if not i:
                play('pause','4+start 80 4+up 20 4+up 20 4+circle 120')
                play('switch','4+right 65')
            print('Practice',i,flush=True)
        print('Finished practice and pause checks')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--run',action='store_true')
    probe(p.parse_args().run)
