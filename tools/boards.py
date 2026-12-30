"""Mission boards, schools and recruitment. Keep the native Japanese name buffers."""
from collections import defaultdict
import struct,sys
from records import DELTA,EN,elf,u,cstr,save,load,fixed_fields,TOKEN,fingerprint
from vwf import asm,dialogue_width
from disc import unpack,entry
from tim2 import pictures
from labels import compile_label
import estate,speakers

FIRST=0x37b988
EMPTY=0x37bb50
END=0x37c258
ROTATE=0x397200
def titles():
    refs=defaultdict(list)
    for p in (*range(0x3232b0,0x330a91,176),0x330b90,0x330cf0,0x330da0):
        a=u(elf,p-DELTA)
        if not FIRST<=a<END or a%8:raise ValueError(hex(p))
        refs[a].append(p)
    if cstr(elf,EMPTY) or len(refs.pop(EMPTY))!=40 or len(refs)!=146:raise ValueError('Mission list')
    for a,ptr in sorted(refs.items()):
        raw=cstr(elf,a)
        yield dict(id=f'E{a:06X}',group='board',addr=a,sig=fingerprint(raw),jp=raw.decode('cp932'),
                   refs=ptr,tokens=[],status='pending')

def labels():
    for p,terms in [(0x3342e0,('Tennen Rishin','Hokushin Itto','Ono Itto','Shindo Munen','Jigen',
                               'Yagyu Shinkage','Other','Hozoin Spear','Bayonet')),
                    (0x334310,('Tama','New Edo','Itto','Kobusho','Satsuma','Choshu','Other','Spear')),
                    (0x3344c0,('High','Center','Low','Hasso'))]:
        for i,s in enumerate(terms):
            a=u(elf,p+4*i-DELTA)
            yield a,(len(cstr(elf,a))+8)//8*8,s
    yield 0x37c348,8,'Draw'
    yield 0x393018,16,'Styles'
    yield 0x393030,8,'None'
    for a,s in [(0x3931f0,'Key'),(0x393210,'Regular'),(0x393230,'Special')]:
        yield a,32,s+'    Allies: %s'

def fields():
    yield from titles()
    yield from fixed_fields((a,'school',n) for a,n,s in labels())

def extent(label):
    # The rotated plane writes 11 rows even when the next pen step is
    # shorter. Reserve that final footprint inside the native strip.
    return dialogue_width(label[:-1])+11 if label else 0
def check(r,value):
    if not value.isascii() or not value.isprintable() or not value.strip() or TOKEN.findall(value)!=r['tokens']:
        raise ValueError((r['id'],value))
    if r['group']=='board':
        if extent(value)>160:raise ValueError((r['id'],extent(value),value))
    elif len(value)>=r['slot'] or len(value.replace('%s','3'))*11>264:raise ValueError((r['id'],value))

def install(game,rows):
    # The 40 blank entries share a real empty byte inside the title pool.
    # The strings are only read as bytes. Leave the pointer table word aligned.
    start=FIRST
    locations={}
    for r in titles():
        key=r['id']
        t=rows[key]
        if t['sig']!=r['sig']:raise ValueError(key)
        s=t['en']
        check(r,s)
        body=s.encode()+b'\0'
        if start<=EMPTY<start+len(body):start=EMPTY+8
        if start+len(body)>END:raise ValueError('Mission title pool full')
        game[start-DELTA:start-DELTA+len(body)]=body
        for p in r['refs']:struct.pack_into('<I',game,p-DELTA,start)
        locations[key]=dict(address=start,width=extent(s),refs=r['refs'])
        start+=len(body)
    print('Mission titles end at',hex(start),'before',hex(END))
    return locations

def prepare(write=False):
    path=EN/'boards.json'
    inputs=sys.stdin.read().splitlines() if '--import' in sys.argv else [r['en'] for r in load(path) if r.get('group')=='board']
    if len(inputs)!=146:raise ValueError(len(inputs))
    records=[]
    for r,s in zip(fields(),inputs+[s for a,n,s in labels()],strict=True):
        check(r,s)
        records.append({**r,'en':s,'status':'reviewed'})
        if '--show' in sys.argv or r['addr'] in (0x37b9c0,0x37bbf8,0x37bf40,0x37c2b8,0x393210):
            print(r['id'],r['jp'],'->',s,extent(s))
    install(bytearray(elf),{r['id']:r for r in records})
    for i,j in [(963,70),(981,75)]:
        d=unpack(entry(i))
        _,w,h,t,o,n,*_=list(pictures(d))[j]
        key=f'T{i}.{j:03}'
        s='Styles to Learn'
        raw=d[o:o+n]
        if len(compile_label(raw,w,h,t,key,s))!=n:raise ValueError(key)
        print(key,s,w,h)
        records.append(dict(id=key,offset=o,w=w,h=h,jp='取得可能剣術',en=s,status='reviewed',sig=fingerprint(raw)))
    print(len(records),'records')
    if write:save(path,records)

def layout(data):
    # The three pairs share one 280x80 page. Trade the unused end
    # of each 132px style field for two more letters of stance text.
    result=bytearray(data)
    for line,i in enumerate((44,52,53)):
        for j in (i,54+line):
            p=0x35f90+296*(j-54)
            old=struct.unpack_from('<4I2f4I',data,p-24)
            stance=j!=i
            expected=(j,1,10,0,447 if stance else 236,183+28*line,
                      132 if stance else 0,22*line,176 if stance else 132,22*(line+1))
            if old!=expected:raise ValueError(('Recruitment panel',old))
            if stance:
                struct.pack_into('<f',result,p-8,405)
                struct.pack_into('<I',result,p,110)
            else:struct.pack_into('<I',result,p+8,110)
    return bytes(result)

def hooks():
    # Flag 0x40 is private to these six 22px runs. A Japanese custom name
    # continues through the stock rasterizer. For ASCII, emit two vertically
    # adjacent source pixels per packed destination byte, bottom row first.
    code={}
    for pc in (0x1d3634,0x1d532c,0x1d536c,0x1d542c,0x1d5464,0x1d5618):
        if elf[pc-DELTA:pc-DELTA+4]!=asm(pc,'addiu $a3,$zero,5'):raise ValueError(hex(pc))
        code[pc]=asm(pc,'addiu $a3,$zero,0x45')
    code[0x16da0c]=asm(0x16da0c,f'jal {ROTATE}')
    # Stock vertical dispatch adds 22 after each rotated letter. Offset
    # that step with the dialogue nibble. Spaces take the stock 11 minus 6.
    code[ROTATE]=asm(ROTATE,"""
        addiu $t0,$v1,-69
        bne $t0,$zero,native
        sltiu $t0,$s0,160
        beq $t0,$zero,native
        addiu $t0,$s0,-159
        beq $t0,$zero,space
        lw $t1,-0x69fc($gp)
        lw $t2,0x28($t1)
        lw $a0,0x38($t1)
        lh $t3,12($t2)
        addiu $t3,$t3,-3
        bne $t3,$zero,skip
        lh $t3,14($t2)
        addiu $t3,$t3,-22
        bne $t3,$zero,skip
        lbu $t3,19($a0)
        addiu $t3,$t3,-4
        bne $t3,$zero,skip
        lhu $t3,20($a0)
        addiu $t3,$t3,-22
        sltu $t3,$t3,$s2
        bne $t3,$zero,skip
        lhu $t3,22($a0)
        addiu $t3,$t3,-11
        sltu $t3,$t3,$s1
        bne $t3,$zero,skip
        nop
        addiu $sp,$sp,-32
        sw $ra,16($sp)
        jal 0x1534b0
        move $a1,$zero
        lw $ra,16($sp)
        addiu $sp,$sp,32
        lw $t0,-0x69fc($gp)
        lw $t1,0x38($t0)
        lhu $t1,20($t1)
        srl $t1,$t1,1
        multu $s1,$t1
        mflo $t2
        addu $t2,$t2,$v0
        srl $t3,$s2,1
        addu $t2,$t2,$t3
        lw $t3,0x28($t0)
        lw $t4,4($t3)
        addu $t3,$t3,$t4
        lw $t4,0x4c($t0)
        multu $s0,$t4
        mflo $t4
        addu $t3,$t3,$t4
        addiu $t3,$t3,126
        lw $t0,0x50($t0)
        move $t4,$zero
      column:
        srl $t5,$t4,2
        addu $t5,$t5,$t3
        andi $t6,$t4,3
        sll $t6,$t6,1
        move $t7,$t2
        addiu $t8,$zero,11
      pair:
        lbu $v0,0($t5)
        lbu $v1,-6($t5)
        srlv $v0,$v0,$t6
        srlv $v1,$v1,$t6
        andi $v0,$v0,3
        andi $v1,$v1,3
        addu $v0,$v0,$t0
        addu $v1,$v1,$t0
        sll $v1,$v1,4
        or $v0,$v0,$v1
        sb $v0,0($t7)
        addiu $t7,$t7,1
        addiu $t8,$t8,-1
        bne $t8,$zero,pair
        addiu $t5,$t5,-12
        addiu $t4,$t4,1
        slti $t5,$t4,11
        bne $t5,$zero,column
        addu $t2,$t2,$t1
      skip:
        lui $t4,0x39
        addu $t4,$t4,$s0
        lbu $t4,0x7400($t4)
        srl $t4,$t4,4
        addu $s1,$s1,$t4
        jr $ra
        addiu $s1,$s1,-22
      space:
        jr $ra
        addiu $s1,$s1,-6
      native:
        j 0x16e100
        nop
    """)
    if len(code[ROTATE])>512:raise ValueError('Rotation code')
    # Name builder has three clients. Use a single lookup and copy for
    # recruitment, including the 17-column paper strip and the detail card.
    code[0x1d8ac8]=asm(0x1d8ac8,f"""
        move $a0,$a2
        move $a2,$zero
        jal {estate.ALLY}
        move $a1,$zero
        move $a1,$v0
        jal 0x130698
        move $a0,$s1
        j 0x1d8b18
        nop
    """)
    code[0x1d53fc]=asm(0x1d53fc,f'jal {speakers.CODE}')
    return code

if __name__=='__main__':prepare('--write' in sys.argv)
