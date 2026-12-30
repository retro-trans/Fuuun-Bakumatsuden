"""R5900 horizontal English advances and centering for the two PS2 faces."""
from keystone import Ks,KS_ARCH_MIPS,KS_MODE_MIPS32
from noto import advance as glyph_advance
BASE=0x397400
ADV=0x3929a0
BRIEF=0x397500
CENTER=0x397550
SUBTITLE=0x397600
MISSION=0x3976b0
def dialogue_width(line):return sum(glyph_advance(1167,c) for c in line)
def width(c):return glyph_advance(1166,c)
def pixels(line):return sum(map(width,line))
def asm(pc,code):
    return bytes(Ks(KS_ARCH_MIPS,KS_MODE_MIPS32).asm('.set noreorder\n'+code,pc)[0])
def hooks():
    # Only glyphs below 160 reach the half-width hook. One byte per ID,
    # low nibble for 18 px, high for 22 px. Preserve non-ASCII defaults.
    table=bytearray([0xb9]*160)
    for code in range(32,127):
        ch=chr(code)
        table[159 if code==32 else code-32]=width(ch)|(dialogue_width(ch)<<4)
    # a1 = cell width, s0 = glyph, v1 = flags. The width difference
    # 22 - 18 is also the shift needed to select the high nibble.
    advance=asm(ADV,"""
      andi $a2,$v1,3
      addiu $a2,$a2,-2
      bne $a2,$zero,normal
      addiu $a2,$a1,-18
      andi $a0,$a2,0xfffb
      bne $a0,$zero,normal
      lui $a0,0x39
      addu $a0,$a0,$s0
      lbu $a0,0x7400($a0)
      srlv $a2,$a0,$a2
      j 0x16db18
      andi $a2,$a2,15
    normal:
      j 0x16db18
      sra $a2,$a1,1
    """)
    # s3 = raw length, v0 = visible byte count. Retain original math for
    # non-ASCII, token-bearing and other-size runs. t6..t9 are caller saved.
    center=asm(CENTER,"""
      addiu $a0,$v1,-9
      andi $t6,$a0,0xfffd
      bne $t6,$zero,fixed
      addiu $t7,$sp,0x260
      bne $s3,$v0,fixed
      sll $a0,$a0,1
      move $t8,$zero
    loop:
      lbu $t9,0($t7)
      beq $t9,$zero,finish
      addiu $t7,$t7,1
      addiu $t9,$t9,-32
      sltiu $t6,$t9,95
      beq $t6,$zero,fixed
      lui $t6,0x39
      bne $t9,$zero,readwidth
      nop
      addiu $t9,$zero,159
    readwidth:
      addu $t6,$t6,$t9
      lbu $t9,0x7400($t6)
      srlv $t9,$t9,$a0
      andi $t9,$t9,15
      b loop
      addu $t8,$t8,$t9
    finish:
      lw $t6,0x120($sp)
      addiu $t6,$t6,-8
      bne $t6,$zero,centered
      move $a0,$t8
      j 0x1e2bfc
      nop
    centered:
      j 0x1e2c58
      sra $a0,$t8,1
    fixed:
      nop
      b finish
      nop""")
    # R5900 three-operand mult t8,v1,v0 retains the original cell count.
    center=center[:-12]+bytes.fromhex('18c06200')+center[-8:]
    # The movie path used to blindly copy two bytes per iteration. Dispatch
    # after %pNNN consumption. Original Japanese and PC name macros keep their
    # original two-byte loop. English is drawn one character at a time.
    subtitle=asm(SUBTITLE,"""
      beq $v1,$zero,exit_sub
      move $t1,$s5
    scan:
      lbu $t2,0($t1)
      addiu $t1,$t1,1
      beq $t2,$zero,begin
      sltiu $t3,$t2,128
      bne $t3,$zero,scan
      nop
      j 0x17dca4
      nop
    begin:
      move $s3,$zero
    next:
      lbu $t0,0($s5)
      beq $t0,$zero,exit_sub
      addiu $s5,$s5,1
      addiu $v0,$zero,10
      bne $t0,$v0,draw
      nop
      bne $s3,$zero,exit_sub
      move $s4,$zero
      b next
      addiu $s3,$zero,24
    draw:
      sltiu $v0,$s4,493
      beq $v0,$zero,exit_sub
      sb $t0,0x8c($sp)
      sb $zero,0x8d($sp)
      addiu $v1,$t0,-32
      sltiu $v0,$v1,95
      beq $v0,$zero,exit_sub
      lui $t1,0x39
      bne $v1,$zero,letter
      nop
      addiu $v1,$zero,159
    letter:
      addu $t1,$t1,$v1
      lbu $v1,0x7400($t1)
      srl $v1,$v1,4
      move $a0,$s4
      move $a1,$s3
      addu $s4,$s4,$v1
      jal 0x16d7c0
      addiu $a2,$sp,0x8c
      b next
      nop
    exit_sub:
      j 0x17ddd0
      nop
    """)
    # The two paper previews share argument layout and a 22 px face.
    # Keep native layout if any byte is non-ASCII (e.g. related pages).
    mission=asm(MISSION,"""
      move $v0,$a0
    scan:
      lb $v1,0($v0)
      addiu $v0,$v0,1
      bltz $v1,old
      nop
      bne $v1,$zero,scan
      nop
      addiu $a3,$zero,2
      addiu $t0,$zero,6
    old:
      j 0x1e26b0
      nop
    """)
    # Profile-only pointers into unused bytes after each lifespan. Player
    # names still come from the save. Keep the chapter-specific Mibu alias.
    def name(pc,reg):
        return asm(pc,f"""
          sltiu $v1,$a0,3
          bne $v1,$zero,old
          nop
          jr $ra
          addiu $v0,{reg},14
        old:
          j 0x1bac70
          nop
        """)
    team=asm(0x3976e0,f"""
        addiu $sp,$sp,-32
        sw $ra,28($sp)
        sw $v0,24($sp)
        jal 0x1ba910
        nop
        lui $v1,0x33
        addiu $v1,$v1,0x4400
        lw $t0,24($sp)
        subu $t1,$v0,$v1
        bne $v0,$v1,base
        addiu $v0,$t0,36
        lui $v0,0x37
        addiu $v0,$v0,-0x6940
      base:
        lw $ra,28($sp)
        j {BRIEF}
        addiu $sp,$sp,32
    """)
    # Only the list caller (return address 0x2283f0) needs abbreviations.
    # t1 is the actual team pointer relative to team 16, stride 12.
    brief=asm(BRIEF,"""
        andi $t2,$ra,0xffff
        ori $t0,$zero,0x83f0
        bne $t2,$t0,full
        lui $t0,0x39
        beq $t1,$zero,short_name
        addiu $t2,$t0,0x74dc
        addiu $t1,$t1,-60
        beq $t1,$zero,short_name
        addiu $t2,$t0,0x74ec
        addiu $t1,$t1,-12
        beq $t1,$zero,short_name
        addiu $t2,$t0,0x75e0
        addiu $t1,$t1,-84
        bne $t1,$zero,full
        addiu $t2,$t0,0x75f0
      short_name:
        move $v0,$t2
      full:
        jr $ra
        nop
    """)
    assert ADV+len(advance)<=0x3929e0 and BRIEF+len(brief)<=CENTER
    assert CENTER+len(center)<=0x3975e0  # profile alias storage
    assert SUBTITLE+len(subtitle)<=MISSION and MISSION+len(mission)<=0x3976e0
    assert 0x3976e0+len(team)<=0x397730
    return {BASE:table, ADV:advance,CENTER:center,SUBTITLE:subtitle,
            0x3974a0:name(0x3974a0,'$v0'),0x3974c0:name(0x3974c0,'$s0'),
            0x3976e0:team,BRIEF:brief,
            0x2281f4:asm(0x2281f4,'jal 0x3974a0'),
            0x2291e8:asm(0x2291e8,'jal 0x3974c0'),
            0x2283e8:asm(0x2283e8,'jal 0x3976e0'),
            0x229250:asm(0x229250,'move $v0,$s0\njal 0x3976e0\nlhu $a0,68($s0)'),
            0x2292b8:asm(0x2292b8,'addiu $a0,$s0,51'),
            0x2292f8:asm(0x2292f8,'move $v1,$a0'),
            0x225bec:asm(0x225bec,'addiu $a0,$zero,0x48e'),
            0x229034:asm(0x229034,'addiu $t2,$zero,8'),
            # D1435 paper view. Keep the topic in the list, skip the second
            # vertical copy (ASCII glyphs corrupt the paper texture there).
            0x263134:asm(0x263134,'move $a0,$zero'),
            0x263184:asm(0x263184,'addiu $a3,$zero,2'),
            0x263198:asm(0x263198,'addiu $t0,$zero,6'),
            # The only calls to this line counter are the two D1438 pages.
            # Count single-byte ASCII. Each line is explicitly ended by LF.
            0x275dfc:asm(0x275dfc,'addiu $v0,$zero,41'),
            0x275e38:asm(0x275e38,'addiu $a2,$a2,1'),
            MISSION:mission,0x1d451c:asm(0x1d451c,f'jal {MISSION}'),
            0x240bec:asm(0x240bec,f'jal {MISSION}'),
            0x17dc94:asm(0x17dc94,f'j {SUBTITLE}'),
            0x16db0c:asm(0x16db0c,f'j {ADV}\nsra $a0,$a1,1'),
            # Right alignment returns to the existing LQ and subtraction.
            0x1e2bf4:asm(0x1e2bf4,f'j {CENTER}\nlw $v1,0x110($sp)'),
            0x1e2c2c:asm(0x1e2c2c,f'j {CENTER}\nnop')}
