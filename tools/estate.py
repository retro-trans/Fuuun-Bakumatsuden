"""Estate, Status, save-slot metadata and combat indicator artwork."""
import struct,sys
from records import EN,ROOT,load,save,elf,DELTA,fingerprint,fixed_fields,cstr,TOKEN,u
from vwf import asm,pixels
import speakers
from disc import entry,unpack
from tim2 import pictures
from labels import compile_label

# The fighter picker gives the date less room than Story Continue.
TABLES=((0x3951d0,0x395220,0x39d8d8,0x395310,0x395340),
        (0x3979c8,0x397a38,0x39d908,0x397b28,0x397b60))
def labels():
    for first,route,ptr,day,blank in TABLES:
        for i in range(10):yield first+8*i,8,f'No. {i+1}',None
        names=('Restor.','Shogun.') if route==0x395220 else ('Restoration','Shogunate')
        for i,s in enumerate(names):yield route+8*i,8,s,ptr+4*i
        for i in range(6):yield route+16+8*i,8,f'Ch. {i+1}',None
        for i in range(10):yield route+64+8*i,8,str(i),None
        yield day,8,' Day ',None
        yield blank,24,' Empty',None
    yield 0x397a18,16,'Normal',None
    yield 0x397a28,16,'Easy',None

def fields():
    # The game originally assembled three literals and three digit cells.
    # Keep the two numerical arguments explicit in the logical record.
    a=0x393730
    parts=[cstr(elf,a+8*i).decode('cp932') for i in range(3)]
    jp=parts[0]+'%d'+parts[1]+' %d'+parts[2]
    yield dict(id=f'E{a:06X}',addr=a,slot=24,sig=fingerprint(elf[a-DELTA:a-DELTA+24]),
               group='estate_date',jp=jp,refs=[],tokens=TOKEN.findall(jp),status='pending')
    for a,size,s,ref in labels():
        r=next(fixed_fields([(a,'save_label',size)]))
        if ref:
            if u(elf,ref-DELTA)!=a:raise ValueError(hex(ref))
            r['refs']=[ref]
        yield r

ART={
    (988,0):('日目','Day'),
    (968,2):('一時停止','Paused'),
    (971,2):('多|江|一|講|薩|他|槍|長|銃|壱|弐','Tam|Edo|Itto|Kob|Sat|Oth|Spr|Cho|Bay|I|II'),
    (971,3):('人','KO'),
    (971,5):('法度 ×','Foul x'),
    (971,7):('再装填！','Reload!'),
    (971,29):('出口付近！','Near Exit!')}
ART[971,15]=ART[971,2]

def day_layout(data):
    # Move the existing day sprite ahead of both digit slots. The game
    # controls their UVs and hides the tens slot on single-digit days.
    for p,x,new in ((0x400,300,244),(0x528,236,338),(0x650,266,368)):
        if struct.unpack_from('<2f',data,p)!=(x,176):
            raise ValueError(('Unexpected day sprite',hex(p)))
        struct.pack_into('<f',data,p,new)

def prepare(write=False):
    en={a:s for a,_,s,_ in labels()}
    en[0x393730]='Ch. %d   Day %d'
    records=[{**r,'en':en[r['addr']],'status':'reviewed'} for r in fields()]
    for (i,j),(jp,s) in ART.items():
        key=f'T{i}.{j:03}'
        d=unpack(entry(i))
        _,w,h,t,o,n,*_=list(pictures(d))[j]
        raw=d[o:o+n]
        if len(compile_label(raw,w,h,t,key,s))!=n:raise ValueError(key)
        records.append(dict(id=key,offset=o,w=w,h=h,jp=jp,en=s,status='reviewed',sig=fingerprint(raw)))
    for r in records:
        if r['id'].startswith('T') or r['id'] in ('E393730','E397A18','E397A38','E395230','E397B28','E395340'):
            print(r['id'],r['jp'],'->',repr(r['en']))
    print(len(records),'display records')
    if write:save(EN/'estate.json',records)
    return records

def validate(rows):
    get=lambda a:rows[f'E{a:06X}']['en']
    for a,size,s,ref in labels():
        if get(a)!=s:raise ValueError(('Slot label or padding',hex(a)))
    date=get(0x393730)
    if not date.isprintable() or len(date)>=24 or TOKEN.findall(date)!=['%d','%d'] or pixels(date%(6,99))>112:
        raise ValueError('Estate date')
    for first,route,ptr,day,blank in TABLES:
        for i in range(10):
            prefix=get(first+8*i)
            # Each Japanese name component occupies up to eight bytes.
            if len(prefix)+18>24 or pixels(prefix+' ')+144>216 or len(prefix+get(blank))>24:raise ValueError(prefix)
        for side in range(2):
            for chapter in range(6):
                for n in range(100):
                    line=get(route+8*side)+' '+get(route+16+8*chapter)
                    if n:line+=get(day)+str(n)
                    if len(line)>(20 if route==0x395220 else 24) or pixels(line)>216:raise ValueError(line)

# Reserve the lesson tail after the previous name code. Long ally names use a
# surname and given initial in both copies of the 144px Status list.
SAVE=0x392a00
SOLO_SLOT=SAVE+0x20
SOLO_TEAM=SAVE+0x50
ALLY=0x392b00
SHORT=0x392b60
END=speakers.PARTS
def lookup(rows):
    data=bytearray()
    for r in speakers.fields():
        if r['group']!='speaker' or r['number']>176:continue
        s=rows[r['id']]['en']
        if pixels(s)<=140 and len(s)*11<=192:continue
        family,given=s.split(' ',1)
        label=f'{family} {given[0]}.'
        if pixels(label)>140 or len(label)>14:raise ValueError(label)
        data.extend(bytes([r['number']])+label.encode().ljust(15,b'\0'))
    data.extend(bytes(16))
    if SHORT+len(data)>END:raise ValueError('Status pool')
    return bytes(data)

def hooks(rows):
    validate(rows)
    code={}
    # The save formatter passes family, space and given name separately.
    # Resolve each field without modifying the slot or any printf arguments
    # beyond the two display pointers. The battle formatter shares this helper.
    code[SAVE]=asm(SAVE,f"""
        move $v1,$ra
        jal {speakers.PARTS}
        nop
        j 0x130170
        move $ra,$v1
    """)
    # Solo passes slot, family, given on the picker and just the two
    # names on its team card. Resolve only the display arguments.
    for addr,family,given in ((SOLO_SLOT,'$a3','$t0'),(SOLO_TEAM,'$a2','$a3')):
        code[addr]=asm(addr,f"""
            move $v1,$ra
            move $t2,{given}
            jal {speakers.PARTS}
            move $t0,{family}
            move {family},$t0
            move {given},$t2
            j 0x130170
            move $ra,$v1
        """)
        if len(code[addr])>0x30:raise ValueError('Solo name wrapper')
    code[ALLY]=asm(ALLY,f"""
        lui $t0,0x39
        addiu $t0,$t0,{SHORT-0x390000}
      again:
        lbu $t1,0($t0)
        beq $t1,$zero,full
        nop
        bne $a0,$t1,again
        addiu $t0,$t0,16
        jr $ra
        addiu $v0,$t0,-15
      full:
        j {speakers.CODE}
        nop
    """)
    if SAVE+len(code[SAVE])>SOLO_SLOT or ALLY+len(code[ALLY])>SHORT:raise ValueError('Code length')
    code[SHORT]=lookup(rows)
    for pc,target,original in ((0x1e85c8,speakers.CODE,0x1bac70),(0x232764,speakers.CODE,0x1bac70),
                               (0x230780,speakers.CODE,0x1bac70),
                               (0x232a6c,ALLY,0x1bac70),(0x232a90,speakers.CODE+0x180,0x1ba910),
                               (0x245514,SAVE,0x130170),(0x25cde8,SAVE,0x130170),
                               (0x272c0c,SOLO_SLOT,0x130170),(0x26a264,SOLO_TEAM,0x130170)):
        if elf[pc-DELTA:pc-DELTA+4]!=asm(pc,f'jal {original}'):raise ValueError(hex(pc))
        code[pc]=asm(pc,f'jal {target}')
    # Compose both counters in one line. Keep zero-based chapter conversion
    # and the game's 99-day display clamp. Leave the real day count intact.
    code[0x1e8628]=asm(0x1e8628,"""
        slti $t0,$s2,100
        bne $t0,$zero,fine
        move $a3,$s2
        addiu $a3,$zero,99
      fine:
        lui $a1,0x39
        addiu $a1,$a1,0x3730
        addiu $a2,$s3,1
        j 0x1e8654
        addiu $a0,$sp,0xa0
    """)
    code[0x1e8658]=bytes(4)
    code[0x1e8674]=asm(0x1e8674,'addiu $t0,$zero,7')
    code[0x1e8688]=asm(0x1e8688,'j 0x1e8730\nnop')
    # Slot sprites are recycled while scrolling. The original padding
    # no longer erases wide entries under proportional advances. Paint
    # the native full-width blank first, using the space in the skipped
    # day formatter above. Textures 59..63 are 120px, the rest >=240px.
    clear=0x1e8690
    if cstr(elf,0x395360)!=bytes.fromhex('8140')*12:raise ValueError('Blank run')
    code[0x25e0a4]=asm(0x25e0a4,f'j {clear}\naddiu $v0,$zero,1')
    code[clear]=asm(clear,"""
        addiu $v1,$s2,-59
        sltiu $v1,$v1,5
        lui $a0,0x39
        beq $v1,$zero,blank
        addiu $a0,$a0,0x5360
        addiu $a0,$a0,12
      blank:
        move $a1,$s2
        move $a2,$s0
        addiu $a3,$zero,6
        sw $v0,0($sp)
        move $t0,$a3
        addiu $t1,$zero,3
        move $t2,$zero
        jal 0x1e26b0
        move $t3,$zero
        addiu $v0,$zero,1
        j 0x25e0ac
        addiu $a3,$zero,6
    """)
    # Versus has its own five reusable pairs of name/date surfaces.
    # Paint the same blank run via the native wrapper before each draw.
    versus=0x1e86e0
    for pc in (0x245660,0x245690):
        if elf[pc-DELTA:pc-DELTA+4]!=asm(pc,'jal 0x2451f0'):raise ValueError(hex(pc))
        code[pc]=asm(pc,f'jal {versus}')
    code[versus]=asm(versus,"""
        addiu $sp,$sp,-32
        sw $ra,28($sp)
        sw $a0,24($sp)
        sw $a1,20($sp)
        lui $a1,0x39
        jal 0x2451f0
        addiu $a1,$a1,0x5360
        lw $a1,20($sp)
        lw $a0,24($sp)
        lw $ra,28($sp)
        j 0x2451f0
        addiu $sp,$sp,32
    """)
    assert clear+len(code[clear])<=versus and versus+len(code[versus])<=0x1e8730
    # Use ASCII separators and padding. The original fill routine overwrites
    # a byte at a time, so multibyte padding could leave a dangling trail byte.
    for a,n in ((0x3952c8,1),(0x3952e0,24),(0x397ae0,1),(0x397af0,24),
                (0x3952b0,0),(0x397ac8,0),(0x395328,0),(0x397b40,0),(0x397b90,24)):
        raw=cstr(elf,a)
        if len(raw)<n or raw.decode('cp932').strip():raise ValueError(hex(a))
        code[a]=(b' '*n).ljust(len(raw)+1,b'\0')
    # Keep both seven-string formats and both zero-day branches. The
    # original suffix now precedes the digits, the last argument is empty.
    for a,day,last in ((0x2455d0,0x5310,'$v0'),(0x25cf04,0x7b28,'$a1')):
        code[a]=asm(a,f'lui $t1,0x39\naddiu $t1,$t1,{day}\naddiu {last},$a3,1')
    return code

if __name__=='__main__':
    prepare('--write' in sys.argv)
