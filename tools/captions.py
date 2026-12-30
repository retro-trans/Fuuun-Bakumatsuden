"""Movie captions drawn into the EE's 16-pixel wide RGBA strips before submission."""
import struct
from PIL import Image
from noto import face as noto_face
from disc import elf,dat,files,hdr,ROOT
from records import DELTA,load,fingerprint
from pss import INDEX,PATHS
from vwf import asm

START=0x38c000
DRAW=START+0x100
SIZE=0xa000
SECTOR=588241+54-SIZE//2048
OFFSET=dat+SECTOR*2048
CUES=ROOT/'work/ui/movie_cues.json'

def hooks():
    if hdr(1145)!=(588241,109353,54,0,350800):raise ValueError('Caption sectors')
    for a,b in ((0x13f97c,'10020424'),(0x13f988,'7cff040c'),(0x150abc,'a43d050c')):
        if elf[a-DELTA:a-DELTA+4].hex()!=b:raise ValueError(hex(a))
    # Copy the game's raw-sector request. The original 0x210-byte movie
    # structure remains at the allocation base. Align the extension for DMA.
    loader=asm(START,f"""
        addiu $sp,$sp,-0x60
        sw $ra,0x50($sp)
        addiu $t0,$v0,0x24f
        addiu $t1,$zero,-64
        and $t0,$t0,$t1
        sw $t0,0x30($sp)
        addiu $t1,$zero,0x824
        sw $t1,0x10($sp)
        sw $zero,0x14($sp)
        sw $zero,0x18($sp)
        lw $t1,-0x6b2c($gp)
        lui $t2,{SECTOR>>16}
        ori $t2,$t2,{SECTOR&65535}
        addu $t1,$t1,$t2
        sw $t1,0x1c($sp)
        sw $zero,0x20($sp)
        ori $t1,$zero,{SIZE}
        sw $t1,0x24($sp)
        sw $zero,0x28($sp)
        sw $zero,0x2c($sp)
        sw $zero,0x34($sp)
        sw $zero,0x38($sp)
        sw $zero,0x3c($sp)
        sw $zero,0x40($sp)
        jal 0x14be10
        addiu $a0,$sp,0x10
        jal 0x14c040
        nop
        lw $ra,0x50($sp)
        addiu $sp,$sp,0x60
        move $a0,$s1
        j 0x13fdf0
        move $a1,$s0
    """)
    # a0 = controller + 0x80, s0 = controller. Use only volatile registers.
    # a1 = pack, a2 = current line, a3 = current decoded buffer (uncached).
    render=asm(DRAW,f"""
        lw $t0,-0x6b24($gp)
        bne $t0,$s0,done
        addiu $a1,$s0,0x24f
        addiu $t0,$zero,-64
        and $a1,$a1,$t0
        lw $t0,0($a1)
        lui $t1,0x3150
        ori $t1,$t1,0x4143
        bne $t0,$t1,done
        lw $t0,0x160($s0)
        addiu $a2,$a1,4
    find:
        lw $t1,0($a2)
        beqz $t1,done
        lw $t2,4($a2)
        bne $t1,$t0,find
        addiu $a2,$a2,8
        addu $a2,$a1,$t2
        lw $t0,0xe4($s0)
        lui $t1,0x11
        ori $t1,$t1,0x8000
        bne $t0,$t1,done
        lw $t1,0xec($s0)
        sltiu $t2,$t1,5
        beqz $t2,done
        nop
        multu $t0,$t1
        lw $a3,0xe0($s0)
        lui $t2,0x2000
        or $a3,$a3,$t2
        mflo $t0
        addu $a3,$a3,$t0
    line:
        lhu $t0,0($a2)
        lw $t1,0x10($s0)
        sltu $t2,$t1,$t0
        bnez $t2,done
        lhu $t0,2($a2)
        sltu $t2,$t1,$t0
        beqz $t2,next
        lhu $t0,4($a2)
        lhu $t1,6($a2)
        sll $t1,$t1,6
        addu $t1,$t1,$a3
        addiu $t2,$a2,12
    letter:
        lbu $t3,0($t2)
        beqz $t3,next
        addiu $t2,$t2,1
        addiu $t3,$t3,-32
        sll $t6,$t3,5
        sll $t3,$t3,6
        addu $t3,$t3,$t6
        addu $t3,$t3,$a1
        addiu $t3,$t3,320
        srl $t4,$t0,4
        sll $t5,$t4,15
        sll $t4,$t4,12
        subu $t4,$t5,$t4
        andi $t5,$t0,15
        sll $t5,$t5,2
        addu $t4,$t4,$t5
        addu $t4,$t4,$t1
        lbu $t5,80($t3)
        addu $t0,$t0,$t5
        addiu $t5,$t3,80
    row:
        lw $t6,0($t3)
        addiu $t3,$t3,4
        beqz $t6,advance
        move $t7,$t4
    pixel:
        andi $t8,$t6,3
        beqz $t8,skip
        sll $t8,$t8,2
        addu $t8,$t8,$a1
        lw $t9,300($t8)
        sw $t9,0($t7)
    skip:
        addiu $t7,$t7,4
        andi $t8,$t7,63
        bnez $t8,same
        srl $t6,$t6,2
        addiu $t7,$t7,0x6fc0
    same:
        bnez $t6,pixel
        nop
    advance:
        bne $t3,$t5,row
        addiu $t4,$t4,64
        b letter
        nop
    next:
        lhu $t0,8($a2)
        b line
        addu $a2,$a2,$t0
    done:
        sync
        j 0x14f690
        nop
    """)
    if START+len(loader)>DRAW or DRAW+len(render)>0x38db00:raise ValueError('Caption hooks')
    return {START:loader,DRAW:render,0x13f97c:asm(0x13f97c,f'ori $a0,$zero,{SIZE+0x250}'),
            0x13f988:asm(0x13f988,f'jal {START}'),0x150abc:asm(0x150abc,f'jal {DRAW}')}

def atlas():
    font=noto_face('caption',18)
    data=bytearray(320+95*96)
    struct.pack_into('<4s',data,0,b'CAP1')
    struct.pack_into('<4I',data,300,0x80000000,0x80555555,0x80aaaaaa,0x80ffffff)
    widths={}
    for i in range(95):
        ch=chr(i+32)
        mask,(dx,dy)=font.getmask2(ch,mode='L',anchor='ls')
        advance=max(1,min(17,round(font.getlength(ch))))
        start=320+i*96
        data[start+80]=widths[ch]=advance
        w,h=mask.size
        if not h:continue
        im=Image.frombytes('L',(w,h),bytes(mask))
        if w>16:im=im.resize((16,h),Image.Resampling.LANCZOS)
        x=max(0,min(dx,16-im.width))
        y=15+dy
        if y<0 or y+h>20:raise ValueError(ch)
        for j in range(h):
            bits=sum(((im.getpixel((k,j))+42)//85)<<(2*(k+x)) for k in range(im.width))
            struct.pack_into('<I',data,start+4*(j+y),bits)
    return data,widths

def signature(c):
    return fingerprint((' '.join([INDEX[PATHS[c['movie']]]['sha256'],str(c['start']),str(c['end']),c['band']])).encode())

def compile_pack(rows,cues=None):
    if cues is None:cues=load(CUES)
    data,widths=atlas()
    loc={}
    names=sorted({c['movie'] for c in cues})
    for i,name in enumerate(names):
        movie=PATHS[name]
        lba=files[movie][0]//2048
        struct.pack_into('<II',data,4+i*8,lba,len(data))
        occupied={'top':0,'bottom':0}
        for c in sorted((c for c in cues if c['movie']==name),key=lambda c:c['start']):
            key,start,end,band=c['id'],c['start'],c['end'],c['band']
            r=rows[key]
            if (not key.startswith('V'+name+'.') or key in loc or r['sig']!=signature(c)
                    or not occupied[band]<=start<end<=INDEX[movie]['frames']):raise ValueError(c)
            occupied[band]=end
            lines=r['en'].split('\n')
            if not 1<=len(lines)<=2:raise ValueError(key)
            positions=[]
            for j,s in enumerate(lines):
                if not s or not s.isascii() or not s.isprintable() or s.strip()!=s:raise ValueError(key)
                w=sum(widths[ch] for ch in s)
                if w>576:raise ValueError((key,s,w))
                y=(6 if band=='top' else 394)+(2*j+2-len(lines))*11
                x=(640-w)//2
                positions.append(dict(offset=len(data)+12,x=x,y=y,width=w))
                n=(len(s)+16)&~3
                data.extend(struct.pack('<5Hxx',start,end,x,y,n)+s.encode().ljust(n-12,b'\0'))
            loc[key]=dict(movie=name,start=start,end=end,lines=positions)
        data.extend(b'\xff\xff'+bytes(10))
    if len(data)>SIZE:raise ValueError(('Captions full',len(data)))
    return bytes(data).ljust(SIZE,b'\0'),loc

def verify(f,rows):
    expected,loc=compile_pack(rows)
    f.seek(OFFSET)
    data=f.read(SIZE)
    if data!=expected:raise ValueError('Caption payload')
    for key,c in loc.items():
        lines=[data[l['offset']:].split(b'\0',1)[0].decode() for l in c['lines']]
        if '\n'.join(lines)!=rows[key]['en']:raise ValueError(key)

def prepare(write):
    from records import save,EN,sys
    cues=load(CUES) if CUES.exists() else []
    out=EN/'movies.json'
    rows={r['id']:r for r in load(EN/'movies.en.json')} if (EN/'movies.en.json').exists() else {}
    for line in sys.stdin:
        if not line.strip():continue
        name,num,start,end,band,s=line.strip().split(' ',5)
        key='V'+name+'.'+num
        c=dict(id=key,movie=name,start=int(start),end=int(end),band=band)
        cues=[a for a in cues if a['id']!=key]+[c]
        rows[key]=dict(id=key,sig=signature(c),en=s.replace('|','\n'),status='reviewed')
    data,loc=compile_pack(rows,cues)
    assert set(loc)==set(rows)
    print(len(loc),'cues,',len(data.rstrip(b'\0')),'bytes used')
    for k in list(rows)[-3:]:print(k,rows[k]['en'],loc[k])
    if write:
        save(CUES,cues)
        save(out,list(rows.values()))

if __name__=='__main__':
    import sys
    prepare('--write' in sys.argv)
