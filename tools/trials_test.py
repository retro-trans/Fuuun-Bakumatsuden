"""Fresh muted boots with no card. Navigate menus using only controller inputs."""
import sys
import replay,trials,extra_labels
from replay import play,OUTPUT,Session,bios,translations
from hq_test import verify

def select(g,cpu=False):
    key='cpu' if cpu else 'p1'
    play(key+'-list','4+circle 150 4+up 40')
    play(key+'-card','4+circle 180')
    play(key+'-confirm','4+up 40 4+circle 100')

def run(vs,execute,screen=False):
    replay.out=replay.out.with_name(replay.out.name+('_screen' if screen else '_versus' if vs else '_trials'))
    tr=translations()
    print(OUTPUT,replay.out,tr['E395130']['en'],flush=True)
    if not execute:return
    replay.out.mkdir(parents=True)
    with Session(bios,OUTPUT) as g:
        replay.game=g
        for key,s in replay.route[:6]:play(key,s)
        if screen:
            play(*replay.route[6])
            play('screen','4+down 30 '*3+'4+circle 185')
            verify(g,979,[21])
            play('reset','4+start 55')
            play('return','4+cross 125')
            return
        for a,data in trials.hooks().items():
            if g.read_memory(a,len(data))!=data:raise ValueError(hex(a))
        play('mode','4+down 30 '*(3 if vs else 4)+'4+circle 410')
        play('loading','4+circle 293')
        verify(g,972,[11])
        g.save_state(replay.out/'loading.p2s')
        play('grid' if vs else 'ranks','212')
        if not vs:
            verify(g,986,[6,11,36,43])
            g.save_state(replay.out/'rows.p2s')
            # Start at the first column. Return to it to play the first trial.
            for column,number in enumerate((572,574,576,578,598)):
                if column:play('rank'+str(number),'4+right 60')
                play('brief'+str(number),'4+circle 380')
                verify(g,986,[41,43])
                s=tr[f'D1436.{number:03}']['en'].encode()
                ram=g.read_memory(0,0x2000000)
                if s not in ram:raise ValueError(number)
                print(number,len(s),'bytes present')
                play('back'+str(number),'4+cross 310')
            play('first','4+left 45 '*4+'4+circle 390')
            play('grid','4+circle 470')
        member=985 if vs else 987
        verify(g,member,sorted(j for i,j in trials.PICTURES|extra_labels.TEXT.keys() if i==member))
        g.save_state(replay.out/'grid.p2s')
        select(g)
        if vs:
            play('cpu','4+circle 450')
            select(g,True)
            play('match','4+circle 245')
            play('change','4+left 75')
            play('quit','4+left 75')
            play('fight','4+right 60 4+right 60')
        play('start','4+circle 415')
        play('battle','470')
        if vs:verify(g,1000,[80])
        g.save_state(replay.out/'battle.p2s')
        play('pause','4+start 75')
        if not vs:
            play('objective','4+up 20 '*3+'4+circle 80')
            play('end','4+cross 60 4+down 35 4+down 35 4+circle 85')
            play('leave','4+left 30 4+circle 400')
            play('after','260')
            verify(g,991,[22,24,28,34,38,41])
            play('retry','4+circle 170')
            for name in ('missions','fighters','quit'):
                play(name,'4+down 120')
        print('Route finished',flush=True)

if __name__=='__main__':run('--versus' in sys.argv,'--run' in sys.argv,'--screen' in sys.argv)
