"""Story name selection, results, mission banners, regions and style artwork."""
from records import EN,elf,u,cstr,save,DELTA,fixed_fields,TOKEN,fingerprint
from disc import entry,unpack
from tim2 import pictures
from vwf import asm,pixels
import sys,struct,estate,speakers
from labels import compile_label,COPIES

# Preserve the lookup IDs of all 48 original input groups in member 1439.
KANA='a i u e o ha hi fu he ho ka ki ku ke ko ma mi mu me mo sa shi su se so ya _ yu _ yo ta chi tsu te to ra ri ru re ro na ni nu ne no wa _ wo _ n'.split()
REGIONS='Kyoto Shinagawa Hakodate Edo Choshu Musashi Omi Osaka Aizu Tosa Mito'.split()
STYLES=['Draw','New Edo','Spear','Satsuma','Bayonet','Itto','Kobusho','Other','Tama','Choshu']

def primary():
    yield 989,3,'倒幕編','Restoration'
    yield 989,5,'佐幕編','Shogunate'
    yield 989,16,'あ行～わ行|英数|記号|決定','|'.join(['' if x=='_' else x for x in KANA]+['ABC','Sym','OK'])
    yield 970,5,'次へ','Next'
    yield 970,14,'結果','Results'
    yield 970,22,'撃破人物|名声値|遂行時間|友好度|総討伐数|討伐数','Defeated|Fame|Time|Bond|Total KOs|KOs'
    # English already gives the unit in the KOs heading. Omit the 人 counter.
    yield 970,46,'人',' '
    for j,(jp,s) in enumerate([('任務失敗','Mission Failed'),('任務成功','Mission Clear'),('任務中断','Mission Aborted')],47):
        yield 970,j,jp,s
    for j,jp,s in [(55,'成長項目','Stat Gains'),(63,'新規取得技','New Skills'),(71,'新規取得流派','New Schools'),
                   (80,'所持品入手','Items Found'),(90,'追加要素','Unlocks')]:
        yield 970,j,jp,s
    for j,jp,s in [(0,'紅組勝利','Red Team Wins'),(1,'敗北','Defeat'),(2,'引き分け','Draw'),
                   (3,'任務開始','Mission Start'),(4,'任務完了','Mission Complete'),(12,'戦闘開始','Battle Start'),
                   (13,'死亡','You Died'),(14,'任務失敗','Mission Failed'),(15,'白組勝利','White Team Wins'),
                   (16,'勝利','Victory'),(17,'任務中断','Mission Aborted')]:
        yield 973,j,jp,s
    for i in (963,981,986):yield i,4,'京都','Kyoto'
    for j,(jp,s) in enumerate(zip('京都 品川 箱館 江戸 長州 武蔵 近江 大坂 会津 土佐 水戸'.split(),REGIONS,strict=True)):
        yield 1149,j,jp,s
    for j,(jp,s) in enumerate(zip('抜刀術 江戸新派剣術 槍術 薩摩剣術 銃剣術 一刀流剣術 講武所剣術 他派剣術 多摩剣術 長州剣術'.split(),STYLES,strict=True)):
        if j:yield 1150,j-1,jp,s
        for i in (1152,1153):yield i,j,jp,s
    for j,(jp,s) in enumerate(zip('抜江槍薩銃一講他多多長','Drw Edo Spr Sat Bay Itto Kob Oth Tam Tam Cho'.split(),strict=True)):
        yield 1151,j,jp,s
    for j,(jp,s) in enumerate(zip('下段 八相 上段 納刀 正眼'.split(),['Low','Hasso','High','Sheathed','Center'],strict=True)):
        yield 1156,j,jp,s

def artwork():
    terms={(i,j):(jp,s) for i,j,jp,s in primary()}
    for (i,j),(jp,s) in terms.items():yield i,j,jp,s
    for (i,j),src in COPIES.items():yield i,j,*terms[src]

def literals():
    for a,size,s in [(0x3308,8,'%d'),(0x3310,16,'%dm %ds'),(0x3330,8,'More'),(0x3338,8,'None'),
                     (0x3348,8,'HP'),(0x3350,8,'+%d'),(0x3358,8,'STR'),(0x3360,8,'AGI'),
                     (0x3368,8,'%s %s'),(0x3378,16,'    '),(0x3388,8,'Break '),(0x3390,8,'Open '),(0x3398,8,'Attack '),
                     (0x34e8,8,' '),(0x34f0,32,'Edit Arts'),(0x3510,32,'Now selectable.'),
                     (0x3530,8,'-'),(0x3538,24,'Legends'),(0x3550,32,'Now playable.'),(0x3570,24,'Versus / Challenge')]:
        yield 0x390000+a,size,s
    for a,weapon in ((0x3933a0,'Blade'),(0x3933e0,'Spear')):
        for j,direction in enumerate(('Down','Up','Sweep','Thrust')):
            yield a+j*16,16,weapon+' vs '+direction
    for j,s in enumerate(('High','Center','Low','Hasso')):
        yield 0x393420+j*16,16,' vs '+s
    for j,s in enumerate(('High','Center','Low','Hasso','Sheathed','Dummy','Spear','Bayonet')):
        yield 0x393468+j*16,16,s+' - '

def fields():
    yield from fixed_fields((a,'results',size) for a,size,_ in literals())
    for a,n,idx in [(0x393958,2,1),(0x393968,2,2),(0x393978,2,1),(0x393988,3,2)]:
        raw=elf[a-DELTA:a-DELTA+8*n]
        jp=b''.join(cstr(elf,a+8*i) for i in range(n))
        if jp!=cstr(elf,0x330fd0+58*idx+10*(a>=0x393978)):raise ValueError(hex(a))
        yield dict(id=f'E{a:06X}',group='name_display',addr=a,slot=8*n,jp=jp.decode('cp932'),
                   sig=fingerprint(raw),refs=[],tokens=[],status='pending')

NAME=0x397100
TABLE=0x3971a0
def install(game,rows):
    locations={}
    for j,r in enumerate(x for x in fields() if x['group']=='name_display'):
        key=r['id']
        t=rows[key]
        s=t['en']
        ref=rows[f'E{0x33100a+58*(j%2):06X}']['en'].split()[j//2]
        if t['sig']!=r['sig'] or s!=ref or len(s)>8:raise ValueError(key)
        a=TABLE+20*j
        raw=r['jp'].encode('cp932').ljust(8,b'\0')+s.encode().ljust(12,b'\0')
        game[a-DELTA:a-DELTA+20]=raw
        locations[key]=dict(address=a+8,width=len(s)*11,refs=[])
    return locations
def hooks():
    # Compare only exact defaults. Keep all four two-byte input cells, their
    # native deletion rules and the original values written to the save.
    code={NAME:asm(NAME,f"""
        lui $t4,0x39
        addiu $t4,$t4,{TABLE-0x390000}
        addiu $t5,$a1,-178
        beq $t5,$zero,family
        nop
        addiu $t4,$t4,40
      family:
        addiu $t5,$zero,2
      again:
        move $t6,$a0
        move $t7,$t4
      compare:
        lbu $t8,0($t6)
        lbu $t9,0($t7)
        bne $t8,$t9,next
        addiu $t6,$t6,1
        bne $t8,$zero,compare
        addiu $t7,$t7,1
        j 0x1e26b0
        addiu $a0,$t4,8
      next:
        addiu $t5,$t5,-1
        bne $t5,$zero,again
        addiu $t4,$t4,20
        j 0x1e26b0
        nop
    """)}
    code[NAME+0x70]=asm(NAME+0x70,"""
        addiu $v1,$zero,46
        j 0x1f16c0
        sw $v1,40($a0)
    """)
    if len(code[NAME])>0x70 or TABLE+80>0x397200:raise ValueError('Name code')
    # Same 24 bytes as the stock loop, followed by group 46 (Latin input).
    code[0x1effec]=asm(0x1effec,'addiu $v1,$zero,46\nsw $v1,40($s0)\nsb $zero,0x2a8($s0)\n'+
                       '\n'.join('sw $zero,'+str(i)+'($s0)' for i in range(16,40,4))+'\nnop\nnop\nnop')
    assert len(code[0x1effec])==0x30
    for pc,old,new in [(0x1ef940,0x1f16c0,NAME+0x70),(0x1f1a14,0x1e26b0,NAME),(0x1f1a50,0x1e26b0,NAME)]+[
            (pc,0x1bac70,estate.ALLY if pc in (0x1dbe40,0x1dc0a4,0x1dc390) else speakers.CODE)
            for pc in (0x1dbe40,0x1dc0a4,0x1dc390,0x1dd5b8,0x1dd628)]:
        if elf[pc-DELTA:pc-DELTA+4]!=asm(pc,f'jal {old}'):raise ValueError(hex(pc))
        code[pc]=asm(pc,f'jal {new}')
    return code

def prepare(write=False):
    from build import translations
    review=translations()
    en={a:s for a,n,s in literals()}
    for j,a in enumerate((0x393958,0x393968,0x393978,0x393988)):
        en[a]=review[f'E{0x33100a+58*(j%2):06X}']['en'].split()[j//2]
    records=[]
    for r in fields():
        s=en[r['addr']]
        if not s.isprintable() or len(s)>=r['slot'] or TOKEN.findall(s)!=r['tokens']:raise ValueError(r)
        records.append({**r,'en':s,'status':'reviewed'})
    data={}
    for i,j,jp,s in artwork():
        if i not in data:data[i]=unpack(entry(i))
        d=data[i]
        _,w,h,t,o,n,*_=list(pictures(d))[j]
        key=f'T{i}.{j:03}'
        raw=d[o:o+n]
        if len(compile_label(raw,w,h,t,key,s))!=n:raise ValueError(key)
        records.append(dict(id=key,offset=o,w=w,h=h,jp=jp,en=s,status='reviewed',sig=fingerprint(raw)))
    by_id={r['id']:r for r in records}
    for (i,j),(a,b) in COPIES.items():
        copy=by_id[f'T{i}.{j:03}']
        master=by_id[f'T{a}.{b:03}']
        if any(copy[k]!=master[k] for k in ('sig','w','h','en')):raise ValueError(copy['id'])
    for r in records:
        if '--show' in sys.argv or r['id'] in ('E393310','E393958','T970.022','T989.016','T973.004','T1149.001','T1156.003'):
            print(r['id'],repr(r['jp']),'->',repr(r['en']))
    print(len(records),len(en),'executable entries and',len(records)-len(en),'graphic entries')
    if write:save(EN/'summary_ui.json',records)

if __name__=='__main__':prepare('--write' in sys.argv)
