"""English speaker and compact HUD tables. Preserve the native save and reading data."""
import struct,sys
from records import ROOT,EN,elf,DELTA,cstr,load,save,fingerprint
from vwf import asm,pixels
FIRST=0x38db00
END=0x38f620
CODE=0x392700
PARTS=0x392da0
SCRATCH=0x392900
TEAM=FIRST+275*6
DATA=TEAM+32*2
GLOSSARY=ROOT/'work/glossary/terms.json'
def fields():
    for base,first,count in ((0x33100a,1,176),(0x3337f0,200,8),(0x3339c0,220,15),(0x333d30,250,25),(0x334340,0,32)):
        for i in range(count):
            team=base==0x334340
            a=base+(12 if team else 58)*i
            b=elf[a-DELTA:a-DELTA+(12 if team else 58)]
            jp=' '.join(cstr(elf,a+k).decode('cp932') for k in ([0] if team else [0,10])).strip()
            yield dict(id=f'E{a:06X}',group='hud_team' if team else 'speaker',addr=a,
                       number=first+i,jp=jp,sig=fingerprint(b),refs=[],tokens=[],status='pending')

def prepare(write=False):
    glossary=load(GLOSSARY)
    lookup={r['jp'].replace(' ',''):r['en'] for r in glossary['names']}
    extra={75:'Okuno Kenichiro',102:'Moriya Matsuzaemon',103:'Nose Kaneroku',
           106:'Ishibashi Kutetsu',107:'Hori Kenjuro',108:'Ohara Yasaji'}
    extra.update(enumerate("""Tanaka Hirotsugu|Nimura Yukichi|Tokita Yagoji|Ichihashi Kamakichi|Akaho Minajuro|Matsukuni Ryoshin|Fujiura Tetsugoro|Shimosaka Shintosai|Kaji Ryoan|Torii Sekisai|Fuchima Kakuji|Kokubo Kazutora|Horikawa Kuro|Hoko Kanzaburo|Suzuki Makusuke|Yutsu Naokichi|Hamagaki Hironosuke|Arahira Tsukuji|Yamashita Anjo|Konno Matasaburo|Kenmotsu Yukinojo|Kawano Michiyuki|Higashiya Akisada|Takahashi Yokoji|Tanabe Hiroichi|Minamigi Magoichi|Tomichika Kinzo|Komamori Magoro|Yamasode Kankichi|Namisada Uzo|Takagi Masataro|Kobashii Matake|Yanazuki Sakichi|Tomoyui Yashichi|Koyama Tesshin|Shinmura Tanosuke|Ashizawa Unroku|Maeda Genzan|Miyazaki Hideyata|Yamamiya Shibasaburo|Sogaike Sanokichi|Nakatsuka Tamejiro|Kumebe Rokuro|Katsushika Kamenoshin|Shirai Atsuji|Oshima Yuichiro|Kawai Takuzo|Tsuda Orisuke|Koshikita Toshin|Hayashizaki Makichi|Yamanaka Chujiro|Mito Umikita|Nagaoka Yoshina|Hadano Chanosuke|Fujitani Kamezo|Sekiguchi Kazuma|Imura Bunjuro|Nishikiori Umetora|Yamauchi Riichiro|Matsuno Hikomaro|Sato Shinnosuke|Kondo-kun|Saigo-don""".split('|'),114))
    extra.update(enumerate('Ronin|Retainer|Corpsman|Sumo Wrestler|Soldier|Shogunate Official|Dignitary|Pupil'.split('|'),200))
    extra.update(enumerate('Townsman|Merchant|Elder|Town Girl|Courtesan|Gatekeeper|Courier|Gambler|Peddler|Farmer|Mountain Ascetic|Mendicant Monk|Monk|Beggar|Head Clerk'.split('|'),220))
    extra.update(enumerate('Ikedaya Innkeeper|Yamatoya Owner|Ronin A|Ronin B|Senpotai Member|Kiheitai Member|Satsuma Soldier|Choshu Retainer|Choshu Ronin|Choshu Soldier|Tomb Guard|Imperial Soldier|Ex-Shogunate Soldier|Shinsengumi Member|Girl|Villager'.split('|'),256))
    teams='Unknown|Satsuma|Choshu|Tosa|Higo|Mito|Settsu|Matsushiro|Kokura|Echigo|Kaientai|Kiheitai|Shogunate|Ex-Shogun.|New Govt.|Roshigumi|Mibu Corps|Shinsengumi|Tomb Guard|Mimawari|Genbukan|Ko-Chiba|Nakanishi|Renpeikan|Shigakukan|Hikone|Aizu|Kishu|Totsukawa|Onogawa|Britain|Loyalists'.split('|')
    rows=[]
    for r in fields():
        n=r['number']
        jp=r['jp'].replace(' ','')
        if r['group']=='hud_team':en=teams[n]
        elif jp in lookup:
            en=lookup[jp]
            if n in extra and extra[n]!=en:raise ValueError((en,extra[n]))
        else:
            en=extra[n]
            if n<=176:
                glossary['names'].append(dict(id=n,jp=jp,en=en,source=f"SLPM_658.13 name and reading {n}"))
            else:glossary.setdefault('speaker_roles',{})[jp]=en
        rows.append({**r,'en':en,'status':'reviewed'})
    print(len(rows),'labels',len(glossary['names']),'glossary names')
    for r in rows:
        if r['number'] in (1,16,65,120,165,204,268):print(r['id'],r['jp'],r['en'])
    if write:
        save(EN/'speakers.json',rows)
        save(GLOSSARY,glossary)
    return rows

# The two top gauges and the smaller ally strip use distinct name lengths.
ROLES={203:'Wrestler',205:'Official',230:'Ascetic',231:'Monk',234:'Clerk',256:'Innkeeper',257:'Owner',
       260:'Senpotai',261:'Kiheitai',262:'Satsuma',263:'Choshu',264:'Ronin',265:'Choshu',
       267:'Imperial',268:'Soldier',269:'Shinsengumi'}
SHORT={31:'Yajiro',40:'Terash.',66:'Shinoh.',91:'Shizuma',119:'Ryoshin',121:'Shimos.',132:'Anjo',
       137:'Yokoji',155:'Tamejiro',157:'Katsush.',163:'Makichi',171:'Umetora',175:'Kondo',176:'Saigo',
       256:'Host',224:'Courtes.',225:'Guard',253:'Tsuyuk.',269:'Shinsen.',273:'Eiichi'}
def variants(n,s):
    main=s if pixels(s)<=98 else ROLES.get(n,s.split()[0])
    ally=SHORT.get(n,ROLES.get(n,s if n>=200 and pixels(s)<=76 else s.split()[0]))
    if max(len(s),len(main),len(ally))>22 or pixels(main)>98 or pixels(ally)>76:raise ValueError((n,s,main,ally))
    return s,main,ally

def compile_labels(rows):
    data=bytearray(DATA-FIRST)
    offsets={}
    def intern(s):
        if s not in offsets:
            offsets[s]=len(data)
            data.extend(s.encode('ascii')+b'\0')
        return offsets[s]
    loc={}
    for r in fields():
        key=r['id']
        t=rows[key]
        s=t['en']
        n=r['number']
        if t['sig']!=r['sig'] or not s.isprintable() or s.strip()!=s or not s or '%' in s:raise ValueError(t)
        if r['group']=='hud_team':
            if pixels(s)>96:raise ValueError(t)
            pos=TEAM-FIRST+2*n
            labels=(s,)
        else:
            pos=n*6
            labels=variants(n,s)
        for j,value in enumerate(labels):struct.pack_into('<H',data,pos+2*j,intern(value))
        loc[key]=dict(address=FIRST+intern(s),width=pixels(s),refs=[],number=n,
                      offsets=FIRST+pos,variants=labels)
    print('Speaker pool',len(data),'of',END-FIRST,'bytes')
    if FIRST+len(data)>END:raise ValueError('Speaker pool full')
    return data,loc

def install(game,rows):
    data,loc=compile_labels(rows)
    if any(game[FIRST-DELTA:END-DELTA]) or any(game[CODE-DELTA:0x392e30-DELTA]):
        raise ValueError('Overlap with field or lesson strings')
    game[FIRST-DELTA:FIRST-DELTA+len(data)]=data
    return loc

def verify(game,rows):
    data,loc=compile_labels(rows)
    if game[FIRST-DELTA:FIRST-DELTA+len(data)]!=data:raise ValueError('Bad name table')
    for key,r in loc.items():
        for i,label in enumerate(r['variants']):
            addr=FIRST+struct.unpack_from('<H',game,r['offsets']-DELTA+2*i)[0]
            if cstr(game,addr)!=label.encode():raise ValueError(key)

def hooks():
    # Resolve dynamic names with the original selector before matching the
    # complete default. Do not redirect text entry, save data or reading lookups.
    match=CODE+0x240
    team=CODE+0x180
    originals=bytearray()
    for n in (1,2,13,14):
        p=0x330fd0+58*n
        originals.extend((cstr(elf,p)+b' '+cstr(elf,p+10)+b'\0').ljust(16,b'\0'))
    select=asm(CODE,f"""
        b common
        move $t8,$zero
        b common
        addiu $t8,$zero,2
        b common
        addiu $t8,$zero,4
      common:
        andi $a0,$a0,0xffff
        sltiu $t0,$a0,3
        bne $t0,$zero,dynamic
        addiu $t0,$a0,-13
        beq $t0,$zero,dynamic
        sltiu $t0,$a0,275
        beq $t0,$zero,fallback
        nop
      lookup:
        lui $t1,0x39
        addiu $t1,$t1,{FIRST-0x390000}
        sll $t0,$a0,1
        sll $t2,$a0,2
        addu $t0,$t0,$t2
        addu $t0,$t0,$t8
        addu $t0,$t0,$t1
        lhu $t0,0($t0)
        beq $t0,$zero,fallback
        nop
        jr $ra
        addu $v0,$t1,$t0
      fallback:
        j 0x1bac70
        addiu $a1,$zero,4
      dynamic:
        addiu $sp,$sp,-32
        sw $ra,16($sp)
        sw $t8,0($sp)
        jal 0x1bac70
        addiu $a1,$zero,4
        lw $t8,0($sp)
        lw $ra,16($sp)
        addiu $sp,$sp,32
        lui $t1,0x39
        addiu $t1,$t1,{match-0x390000}
        addiu $a0,$zero,1
      test:
        move $t2,$v0
        move $t3,$t1
      loop:
        lbu $t4,0($t2)
        lbu $t5,0($t3)
        bne $t4,$t5,next
        addiu $t2,$t2,1
        bne $t4,$zero,loop
        addiu $t3,$t3,1
        b lookup
        nop
      next:
        addiu $a0,$a0,1
        addiu $t1,$t1,16
        addiu $t2,$a0,-3
        bne $t2,$zero,check
        nop
        addiu $a0,$zero,13
      check:
        sltiu $t2,$a0,15
        bne $t2,$zero,test
        nop
        move $t0,$v0
        move $t2,$v0
        addiu $t1,$zero,32
      split:
        lbu $t3,0($t2)
        beq $t3,$zero,unchanged
        nop
        bne $t3,$t1,split
        addiu $t2,$t2,1
        move $v1,$ra
        jal {PARTS}
        nop
        move $ra,$v1
        lui $v0,0x39
        addiu $v0,$v0,{SCRATCH-0x390000}
        move $t3,$v0
        addiu $t6,$v0,31
        addiu $t4,$zero,32
      copy:
        lbu $t5,0($t0)
        addiu $t0,$t0,1
        beq $t5,$t4,separator
        nop
        bne $t5,$zero,store
        nop
      separator:
        move $t0,$t2
        move $t5,$t4
        move $t4,$zero
      store:
        beq $t3,$t6,unchanged
        sb $zero,0($t3)
        sb $t5,0($t3)
        bne $t5,$zero,copy
        addiu $t3,$t3,1
      unchanged:
        jr $ra
        nop
    """)
    affiliation=asm(team,f"""
        addiu $sp,$sp,-32
        sw $ra,16($sp)
        jal 0x1ba910
        nop
        lw $ra,16($sp)
        addiu $sp,$sp,32
        lui $t0,0x33
        addiu $t0,$t0,0x4340
        subu $t0,$v0,$t0
        sltiu $t1,$t0,384
        beq $t1,$zero,ret
        lui $t1,0x39
        addiu $t1,$t1,{FIRST-0x390000}
      stride:
        addiu $t0,$t0,-12
        bgez $t0,stride
        addiu $t1,$t1,2
        lhu $v0,{TEAM-FIRST-2}($t1)
        lui $t1,0x39
        addiu $t1,$t1,{FIRST-0x390000}
        addu $v0,$v0,$t1
      ret:
        jr $ra
        nop
    """)
    assert CODE+len(select)<=team and team+len(affiliation)<=SCRATCH and SCRATCH+32<=match and match+len(originals)<=0x392e30
    code={CODE:select,team:affiliation,match:bytes(originals)}
    # Compare exact default parts with the name-entry table. The family
    # may end with an ASCII separator (dialogue) or NUL (slot list).
    from summary_ui import TABLE
    code[PARTS]=asm(PARTS,f"""
        lui $t3,0x39
        addiu $t3,$t3,{TABLE-0x390000}
        addiu $t4,$zero,4
      part:
        sltiu $t5,$t4,3
        move $t6,$t0
        beq $t5,$zero,family
        addiu $t7,$zero,32
        move $t6,$t2
        move $t7,$zero
      family:
        move $t8,$t3
      compare:
        lbu $t9,0($t6)
        lbu $v0,0($t8)
        bne $t9,$t7,check
        addiu $t6,$t6,1
        move $t9,$zero
      check:
        bne $v0,$t9,next
        addiu $t8,$t8,1
        bne $v0,$zero,compare
        nop
        beq $t5,$zero,surname
        nop
        jr $ra
        addiu $t2,$t3,8
      surname:
        addiu $t0,$t3,8
      next:
        addiu $t4,$t4,-1
        bne $t4,$zero,part
        addiu $t3,$t3,20
        jr $ra
        nop
    """)
    assert PARTS+len(code[PARTS])<=0x392e30
    # The shared Noto advance hook in vwf.py now owns 0x3929a0.
    # The Legends player uses the active slot but has a fixed roster ID
    # at the gauge call. Story slots still consult the current save name.
    code[0x3929e0]=asm(0x3929e0,f"""
        addiu $t0,$v0,-3
        sltiu $t0,$t0,13
        beq $t0,$zero,player
        nop
        move $a0,$v0
      player:
        j {CODE+8}
        nop
    """)
    for target,sites in ((CODE,[0x17dbc4,0x1c08f4]),(CODE+8,[0x1c86ec,0x1c986c,0x1c9888,0x1cb48c]),
                         (0x3929e0,[0x1c86bc]),
                         (CODE+16,[0x1c9e50]),(team,[0x1c98ec,0x1c998c])):
        for a in sites:
            original=0x1ba910 if target==team else 0x1bac70
            if elf[a-DELTA:a-DELTA+4]!=asm(a,f'jal {original}'):raise ValueError(hex(a))
            code[a]=asm(a,f'jal {target}')
    # Both dialogue paths receive the complete name on the first call.
    code[0x17dbdc]=asm(0x17dbdc,'lui $v0,0x39\naddiu $v0,$v0,0x2f68')
    code[0x1c090c]=asm(0x1c090c,'nop')
    code[0x1c0914]=asm(0x1c0914,'lui $a1,0x38')
    code[0x1c0928]=asm(0x1c0928,'addiu $a1,$a1,-0x3c88')
    assert cstr(elf,0x392f68)==b'' and cstr(elf,0x37c378)==b'%s'
    return code

if __name__=='__main__':
    rows=prepare()
    compile_labels({r['id']:r for r in rows})
    print('Hook sizes',[(hex(p),len(c)) for p,c in hooks().items()])
    if '--write' in sys.argv:prepare(True)
