"""Start each guided lesson from a matching training_test.py checkpoint."""
from replay import Session,OUTPUT,VERSION,emu,bios
import time,re,argparse

def probe(run,execute):
    prefix='v'+VERSION.replace('.','')+'_'
    if not re.fullmatch(prefix+r'[0-9]{8}_[0-9]{6}_training',run):raise ValueError(run)
    checkpoint=emu/'runs'/run/'training.p2s'
    out=emu/'runs'/time.strftime(prefix+'%Y%m%d_%H%M%S_lessons')
    print(OUTPUT,checkpoint,out,flush=True)
    if not execute:return
    out.mkdir(parents=True)
    with Session(bios,OUTPUT) as g:
        def press(button,n):
            g.step(4,[button])
            return g.step(n,[])[0]
        for topic in range(18):
            g.load_state(checkpoint)
            for _ in range(topic):press('down',35)
            press('circle',90)
            press('circle',290).save(out/f'lesson{topic:02}.png')
            if topic>=16:
                g.save_state(out/f'lesson{topic:02}.p2s')
                g.step(350,[])[0].save(out/f'later{topic:02}.png')
            print(topic,flush=True)
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('run')
    parser.add_argument('--run',action='store_true',dest='execute')
    opt=parser.parse_args()
    probe(opt.run,opt.execute)
