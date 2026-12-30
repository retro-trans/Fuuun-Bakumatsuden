"""Cold-load a private copy of slot one, then visit HQ submenus."""
import argparse,shutil,re
import replay
from replay import emu,Session,OUTPUT,bios,archive,translations
from tim2 import pictures

route=[
 ('hq','520 510 550 5+start 210 4+start 80 5+circle 280 5+start 90 5+circle 250 5+circle 350 5+circle 55 5+circle 600'),
 ('status','4+down 24 4+down 24 4+circle 240'),
 ('items','4+circle 308'),
 ('items2','4+r1 150'),
 ('allies','4+cross 150 4+down 24 4+circle 210'),
 ('return','4+cross 150 4+cross 250'),
 ('archives','4+down 24 4+circle 320'),
 ('timeline','4+down 24 4+circle 220'),
 ('history','4+circle 150'),
 ('movies','4+cross 120 4+cross 150 4+down 24 4+circle 180'),
 ('profiles','4+cross 150 4+down 24 4+circle 240'),
 ('arts','4+cross 150 4+cross 290 4+up 24 4+up 24 4+circle 490 400'),
 ('draw','4+down 200')]
def verify(game,i,indices):
    data=archive(i)
    desc=list(pictures(data))
    ram=game.read_memory(0,0x2000000)
    for j in indices:
        _,w,h,t,o,n,*_=desc[j]
        where=ram.find(data[o:o+n])
        if where<0:raise ValueError(('texture absent',i,j))
    print(i,indices,'present')
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('save_run')
    parser.add_argument('--run',action='store_true')
    args=parser.parse_args()
    if not re.fullmatch('en_[0-9]{8}_[0-9]{6}',args.save_run):raise ValueError(args.save_run)
    src=emu/'runs'/args.save_run/'storage'
    replay.out=replay.out.with_name(replay.out.name+'_hq')
    print(OUTPUT,replay.out,src,route)
    if args.run:
        replay.out.mkdir(parents=True)
        card=replay.out/'storage'
        shutil.copytree(src,card)
        with Session(bios,OUTPUT,storage=card) as game:
            replay.game=game
            for name,steps in route:
                replay.play(name,steps)
                if name=='hq':
                    game.save_state(replay.out/'estate.p2s')
                    verify(game,976,[1,2,4,7,8,9,10,11,12,13])
                    verify(game,964,[14,18,25])
                elif name=='items':
                    verify(game,980,[31,35,39,41,73,74])
                    for k,v in translations().items():
                        if k.startswith('E36D'):
                            s=v['en'].encode()+b'\0'
                            assert game.read_memory(int(k[1:],16),len(s))==s
                elif name=='timeline':
                    verify(game,983,[39,40,44,53])
                    game.save_state(replay.out/'timeline.p2s')
                elif name=='movies':
                    game.save_state(replay.out/'movies.p2s')
                elif name=='arts':
                    verify(game,982,[187,188,189,190,191,192,4,14,79,256,278,299,334])
                    game.save_state(replay.out/'arts.p2s')
            for j,menu in enumerate(('forms','drawing','auto','skills','combos')):
                game.load_state(replay.out/'arts.p2s')
                replay.play(menu,'4+down 24 '*j+'4+circle 210')
                game.save_state(replay.out/(menu+'.p2s'))
