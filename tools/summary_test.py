"""Check both default names, Latin input, mission banner and results from local runs."""
import argparse,re
import replay
from replay import emu,bios,OUTPUT,Session,VERSION,play
from hq_test import verify

def run(g,paths):
    replay.game=g
    for path,pair in zip(paths[:2],[(b'Miyamoto',b'Sosuke'),(b'Akizuki',b'Kojiro')]):
        g.load_state(path/'name.p2s')
        verify(g,989,[3,5,16])
        for a,s in zip([0xef2be0,0xef2c40],pair):
            assert g.read_memory(a,len(s)+1)==s+b'\0',g.read_memory(a,12)
        assert g.read_memory(0x133b908,4)==bytes([46,0,0,0])
    g.load_state(paths[0]/'name.p2s')
    a=0x133b8f0
    family=g.read_memory(a,12)
    play('abc','4+circle 25')
    g.load_state(paths[0]/'name.p2s')
    play('given','4+start 60 4+circle 60')
    assert g.read_memory(0x133b908,4)==bytes([46,0,0,0])
    play('custom','4+triangle 18 4+triangle 18 4+circle 20 4+down 15 4+circle 25')
    expected=bytearray(12)
    for i in range(4):
        if i:play('letter'+str(i),'4+circle 20 4+down 15 '+'4+right 14 '*i+'4+circle 25')
        expected[3*i:3*i+2]=bytes([0x82,0x60+i])
        # Delete clears the leading byte only. Ignore the stale trail byte in an empty cell.
        live=g.read_memory(a,24)
        end=12+3*(i+1)
        assert live[:end]==family+expected[:end-12] and not any(live[end::3]),live.hex()
    play('accept','4+start 20 4+circle 100')
    g.load_state(paths[2]/'postfight.p2s')
    play('complete','580 420')
    verify(g,973,[4])
    verify(g,1396,[0])
    # The cutscene uses its own texture. Check actual screen output as well.
    from PIL import Image
    with Image.open(replay.out/'complete.png') as im:
        bounds=im.convert('L').point(lambda v:255 if v>40 else 0).getbbox()
        if not bounds or not 15<=bounds[3]-bounds[1]<=36 or bounds[2]-bounds[0]<225:
            raise ValueError(('Unexpected mission banner',bounds))
    g.load_state(paths[2]/'results.p2s')
    verify(g,970,[5,14,22,47,48,49,55,63,71,80,90])
    for addr,s in [(0xef2b80,b'Miyamoto Sosuke'),(0xef2ca0,b'Saito Kenmotsu')]:
        assert g.read_memory(addr,len(s)+1)==s+b'\0',g.read_memory(addr,24)
    print('Both routes, four Latin cells, mission banner and results OK')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('runs',nargs=3,help='Restoration, Shogunate and Easy chapter run folders')
    parser.add_argument('--run',action='store_true')
    args=parser.parse_args()
    v='v'+VERSION.replace('.','')
    paths=[]
    for key,pattern in zip(args.runs,[v+'_TIME',v+'_TIME_shogunate','en_TIME']):
        if not re.fullmatch(pattern.replace('TIME','[0-9]{8}_[0-9]{6}'),key):raise ValueError(key)
        paths.append(emu/'runs'/key)
    replay.out=replay.out.with_name(replay.out.name+'_summary')
    print(OUTPUT,replay.out,args.runs,flush=True)
    if args.run:
        replay.out.mkdir(parents=True)
        with Session(bios,OUTPUT) as g:run(g,paths)
