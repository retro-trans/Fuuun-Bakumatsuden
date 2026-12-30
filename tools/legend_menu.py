"""Legends selection, preparations and team confirmation. Leave the roster intact."""
import sys
from disc import entry,unpack,elf
from records import EN,save,load,fingerprint,DELTA,cstr
from tim2 import pictures
from vwf import asm
import speakers

# Picture order differs from the display order and skips Kimura.
ORDER=(8,11,4,5,9,10,12,7,3,15,13,6)
SHARED={17:74,18:101,20:16,21:17,22:19,23:20,24:21,25:23,45:74,47:101,
        53:108,55:110,59:114,65:120,66:121,67:122,68:123,69:124,70:125,72:74}
UNIQUE={19:'Prepare',26:'Start the mission.',46:'Character',64:'Team',
        73:'choose Deploy.',74:'Check your team. When you are ready,'}

def hooks():
    # The upper right roster header calls the formatter with family and given
    # names. Supply the complete English name and consume just one argument.
    # Only the two vertical text runs use the board renderer's rotation flag.
    if cstr(elf,0x3950f8)!=b'%s %s' or cstr(elf,0x394940)!=b'%s':raise ValueError('Name formats')
    code={}
    for a,old,new in [(0x23faa0,'jal 0x1bac70',f'jal {speakers.CODE}'),
                      (0x23fae8,'addiu $a1,$a1,0x50f8','addiu $a1,$a1,0x4940'),
                      (0x241a18,'jal 0x1bac70',f'jal {speakers.CODE}'),
                      (0x241a2c,'addiu $a3,$zero,5','addiu $a3,$zero,0x45'),
                      (0x241a64,'addiu $a3,$zero,5','addiu $a3,$zero,0x45')]:
        if elf[a-DELTA:a-DELTA+4]!=asm(a,old):raise ValueError(hex(a))
        code[a]=asm(a,new)
    return code

def records():
    from labels import compile_label
    tables={i:unpack(entry(i)) for i in (964,981,993,1145)}
    info={i:list(pictures(b)) for i,b in tables.items()}
    def plane(i,j):
        _,w,h,t,o,n,pal,c=info[i][j]
        return w,h,t,c,tables[i][o:o+n+pal]
    def row(i,j,en):
        _,w,h,t,o,n,*_=info[i][j]
        raw=tables[i][o:o+n]
        key=f'T{i}.{j:03}'
        new=compile_label(raw,w,h,t,key,en)
        if len(new)!=n or new==raw:raise ValueError(key)
        return dict(id=key,en=en,status='reviewed',sig=fingerprint(raw),offset=o,w=w,h=h)
    labels={r['id']:r['en'] for f in EN.glob('*.en.json') for r in load(f)}
    for j,master in SHARED.items():
        if plane(993,j)!=plane(964,master):raise ValueError((j,master))
        yield row(993,j,labels[f'T964.{master:03}'])
    for j,en in UNIQUE.items():yield row(993,j,en)
    for j,number in enumerate(ORDER):
        en=labels[f'E{0x330fd0+58*number:06X}']
        yield row(1145,j,en)
        if number==3:
            if plane(981,40)!=plane(1145,j):raise ValueError('Sakamoto image')
            yield row(981,40,en)

if __name__=='__main__':
    rows=list(records())
    print(len(rows),'pictures,',len(hooks()),'checked instruction changes')
    for r in rows:print(r['id'],r['en'])
    if '--write' in sys.argv:save(EN/'legend_menu.json',rows)
