"""Vertical English nameplates for event targets, drawn onto native TIM2 planes."""
from functools import lru_cache
from noto import face as noto_face
from PIL import Image,ImageDraw
import numpy as np
import struct
import speakers
from records import DELTA,elf,u
from vwf import asm
from tim2 import pictures
from disc import entry,unpack

HANDLER=0x17de94
DRAW=0x17e008
WIDTHS=0x17e400
FONT=0x38c300
END=FONT+95*64
TABLE=0x2a3120

def targets():
    for k in range(208):
        i,target=struct.unpack_from('<II',elf,TABLE+8*k-DELTA)
        if 1383<=i<=1391:
            base=0x3344d0+10*target-DELTA
            yield k,i,target,struct.unpack_from('<H',elf,base)[0],elf[base+6]

@lru_cache(None)
def font():
    f=noto_face('target',15)
    body=bytearray()
    widths=bytearray()
    for ch in map(chr,range(32,127)):
        im=Image.new('L',(32,16))
        l,t,r,b=f.getbbox(ch,anchor='ls')
        ImageDraw.Draw(im).text((-l,12),ch,font=f,anchor='ls',fill=255)
        w=max(1,min(8,r-l))
        im=im.crop((0,0,max(1,r-l),16)).resize((w,16),Image.Resampling.LANCZOS)
        a=np.zeros((8,16),'u1')
        a[:w,:]=((np.array(im,dtype='i4')*3+127)//255).T[:,::-1]
        body.extend((a[:,::2]|(a[:,1::2]<<4)).tobytes())
        widths.append(5 if ch==' ' else w+1)
    assert END<=speakers.FIRST and len(body)==END-FONT
    return bytes(body),bytes(widths)

def plane(s,height):
    glyphs,widths=font()
    d=bytearray(12*height)
    y=3
    for c in s.encode('ascii'):
        j=c-32
        if not 0<=j<95 or y+8>height:raise ValueError((s,y,height))
        for k in range(8):
            o=(y+k)*12+2
            pos=j*64+8*k
            d[o:o+8]=glyphs[pos:pos+8]
        y+=widths[j]
    return bytes(d)

def check(rows):
    aliases={(r['group'],r['number']):rows[r['id']]['en'] for r in speakers.fields()}
    found={}
    for k,i,target,n,a in targets():
        name=aliases['speaker',n]
        team=aliases['hud_team',a]
        plane(name,192)
        plane(team,136)
        found[k]=(i,target,name,team)
    if len(found)!=169:raise ValueError('Event target table changed')
    return found

def hooks():
    # The nine cases differ only in the final branch back to the same epilogue.
    # Share the first handler and use the second through eighth cases for code.
    for k in range(9):
        p=HANDLER+0x174*k
        if u(elf,0x37ae80+4*k-DELTA)!=p or elf[p-DELTA:p-DELTA+0x16c]!=elf[HANDLER-DELTA:HANDLER-DELTA+0x16c]:
            raise ValueError(hex(p))
    glyphs,widths=font()
    code={0x37ae80:struct.pack('<9I',*([HANDLER]*9)),FONT:glyphs,WIDTHS:widths}
    for pc,old in [(0x17df08,0x17fed0),(0x17df78,0x17fed0),(0x17dfb8,0x17fe40),(0x17dff8,0x17fe40)]:
        if elf[pc-DELTA:pc-DELTA+4]!=asm(pc,f'jal {old}'):raise ValueError(hex(pc))
        code[pc]=asm(pc,f'jal {DRAW}')
    # s1 points to the target index throughout the shared case. Preserve the
    # original arguments for the Japanese custom-name fallback. No card writes.
    code[DRAW]=asm(DRAW,f"""
        addiu $sp,$sp,-96
        sw $ra,80($sp)
        sw $a0,32($sp)
        sw $a1,36($sp)
        sw $a2,40($sp)
        sw $a3,44($sp)
        jal 0x1ba9b0
        lhu $a0,0($s1)
        lw $t0,36($sp)
        addiu $t1,$t0,-3
        beq $t1,$zero,team
        nop
        beq $t0,$zero,team
        nop
        lhu $a0,0($v0)
        move $a2,$zero
        move $a3,$zero
        jal {speakers.CODE}
        addiu $a1,$zero,4
        b validate
        nop
      team:
        jal {speakers.CODE+0x180}
        lbu $a0,6($v0)
      validate:
        sw $v0,48($sp)
        move $t0,$v0
      nextbyte:
        lbu $t1,0($t0)
        beq $t1,$zero,begin
        addiu $t1,$t1,-32
        sltiu $t2,$t1,95
        bne $t2,$zero,nextbyte
        addiu $t0,$t0,1
        lw $a0,32($sp)
        lw $a1,36($sp)
        lw $a2,40($sp)
        lw $a3,44($sp)
        lw $ra,80($sp)
        addiu $sp,$sp,96
        beq $a1,$zero,originalteam
        addiu $t0,$a1,-3
        beq $t0,$zero,originalteam
        nop
        j 0x17fed0
        nop
      originalteam:
        j 0x17fe40
        nop
      begin:
        lw $a0,32($sp)
        lw $a1,4($a0)
        addiu $a2,$zero,1
        jal 0x1713c0
        move $a0,$zero
        jal 0x175c90
        move $a0,$v0
        lw $a0,4($v0)
        jal 0x153f60
        lw $a1,36($sp)
        sw $v0,52($sp)
        jal 0x16d640
        move $a0,$v0
        move $a0,$zero
        jal 0x16d690
        move $a1,$zero
        lw $a0,52($sp)
        jal 0x1534b0
        move $a1,$zero
        lw $t0,52($sp)
        lw $t1,8($t0)
        addu $t1,$t1,$v0
        addiu $t1,$t1,-96
        addiu $t2,$v0,36
        lw $t3,48($sp)
        lui $t4,0x39
        addiu $t4,$t4,{FONT-0x390000}
        lui $t5,0x18
        addiu $t5,$t5,{WIDTHS-0x180000}
      letter:
        lbu $t6,0($t3)
        beq $t6,$zero,done
        sltu $t7,$t1,$t2
        bne $t7,$zero,done
        addiu $t6,$t6,-32
        addu $t7,$t5,$t6
        lbu $t7,0($t7)
        sll $t6,$t6,6
        addu $t6,$t4,$t6
        addiu $t8,$zero,8
        move $t9,$t2
      row:
        lhu $v1,0($t6)
        lhu $a0,2($t6)
        lhu $a1,4($t6)
        lhu $a2,6($t6)
        sh $v1,2($t9)
        sh $a0,4($t9)
        sh $a1,6($t9)
        sh $a2,8($t9)
        addiu $t6,$t6,8
        addiu $t8,$t8,-1
        bne $t8,$zero,row
        addiu $t9,$t9,12
        sll $a0,$t7,1
        addu $a0,$a0,$t7
        sll $a0,$a0,2
        addu $t2,$t2,$a0
        b letter
        addiu $t3,$t3,1
      done:
        lw $ra,80($sp)
        jr $ra
        addiu $sp,$sp,96
    """)
    assert DRAW+len(code[DRAW])<=WIDTHS and WIDTHS+len(widths)<0x17eba0
    return code

if __name__=='__main__':
    from build import translations
    for i in range(1383,1392):
        pics=list(pictures(unpack(entry(i))))
        for j in (0,1,3,4):
            _,w,h,t,o,n,pal,c=pics[j]
            assert w==24 and t==4 and n==h*12 and h==(136 if j in (0,3) else 192)
    targets_en=check(translations())
    print(len(targets_en),targets_en[54],len(hooks()[DRAW]),len(font()[0]))
