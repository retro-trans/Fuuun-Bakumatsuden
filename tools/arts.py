"""Edit Arts tables, counter labels, team moves and isolated UI graphics."""
from records import EN,elf,u,cstr,save,DELTA,fixed_fields,TOKEN,fingerprint
from disc import entry,unpack
from tim2 import pictures
from vwf import asm,pixels
from arts_names import names,ACTIONS,COMBOS
import sys
MOVES=0x2a5730
TEAM=0x2cd960
DIGITS=(0x366630,0x366820,0x3668f0,0x366bc0)
def text():
    for i,s in enumerate(names(ACTIONS,492)):
        yield MOVES+i*24,13,'action_name',s
    for i,s in enumerate(names(COMBOS,56)):
        yield TEAM+i*176,28,'team_move',s
    for a in DIGITS:
        # The game copies exactly two bytes at n*2 over the first pair of 00x.
        yield a,24,'hit_count',''.join(f'{i:2d}' for i in range(11))
    yield 0x393ec0,16,'hit_count','00x'
    for a,b,s in [(0x37b8b0,32,'All fighters\nuse swords.'),
                  (0x37b8d0,48,'Someone on either\nside uses a spear.'),
                  (0x37b900,32,'Only Harada\nuses a spear.'),
                  (0x37b920,32,'Only Miyoshi\nuses a spear.')]:
        yield a,b,'team_rule',s
    for i,s in enumerate(['Normal','Attack','Defense','All Sides']):
        yield 0x394528+i*16,16,'art_label',s
    for i,s in enumerate(['2','3','4','Dn.','Up','Swp.','Jab','High','Mid','Low','Has.','Draw','Def.','Spr.','Bay.']):
        yield 0x394568+i*8,8,'art_label',s
    yield 0x394760,8,'art_label','Locked'
    for i,s in enumerate(['Attack','S.Par.','Parry','Open','Break','Attack','?']):
        yield 0x3947a8+i*8,8,'art_label',s
    help=['Attack\nThe basic attack\nof your form.\nYou must always\nhave one equipped.']
    def parries(weapon):
        for heading,move in [('Down','a downward cut'),('Up','a rising cut'),('Sweep','a sweep'),('Thrust','a thrust')]:
            yield f'{heading}\nThis parry only\nworks against\n{move}\nfrom an enemy\nwielding a {weapon}.'
    help.extend(parries('sword'))
    for s in ('High','Center','Low','Hasso'):
        help.append(f'{s}\nUse this opening\nmove against a\nswordsman. It only\nworks if your foe\nis in {s} stance.')
    help.append('Guard\nBreak a sword\nwielder\'s guard.\nThis works only\nwhile your foe\nis guarding.')
    help.extend(parries('spear'))
    for i,s in enumerate(help):
        a=u(elf,0x366b20+4*i-DELTA)
        end=u(elf,0x366b24+4*i-DELTA) if i<13 else 0x394528
        yield a,end-a,'art_help',s

def fields():
    yield from fixed_fields((a,g,n) for a,n,g,_ in text())

def validate(r,s):
    g=r['group']
    limit={'action_name':108,'team_move':206,'team_rule':173,'art_help':171,'hit_count':210,'art_label':96}[g]
    if len(s)>=r['slot'] or not s.isascii() or not all(l.isprintable() and pixels(l)<=limit for l in s.split('\n')):
        raise ValueError((r['id'],repr(s),r['slot'],max(map(pixels,s.split('\n')))))
    if g=='hit_count' and s!=('00x' if r['addr']==0x393ec0 else ''.join(f'{i:2d}' for i in range(11))):
        raise ValueError(r['id'])
    if g=='action_name' and r['addr']>=MOVES+381*24 and not s.startswith(':' if r['addr']<MOVES+425*24 else '*'):
        raise ValueError(r['id'])

def hooks():
    from speakers import CODE
    # The team-move requirement needs the full ally name only once.
    code={}
    for call in (0x1fa1a4,0x221ef4,0x22244c):
        for a,old,new in ((call,'jal 0x1bac70',f'jal {CODE}'),(call+0x34,'addiu $a1,$a1,0x47e0','addiu $a1,$a1,0x4940')):
            if elf[a-DELTA:a-DELTA+4]!=asm(a,old):raise ValueError(hex(a))
            code[a]=asm(a,new)
    if cstr(elf,0x394940)!=b'%s':raise ValueError('Name format')
    return code

def artwork():
    for start in (0,17,34):
        for j,jp,s in [(6,'壱','I'),(7,'弐','II'),(8,'抜','Draw')]:
            yield start+j,jp,s
    for j in (3,20,37,78,96,128,157):
        yield j,'切下|切上|横払|突き|上段|正眼|下段|八相|防御','Down|Up|Sweep|Thrust|High|Center|Low|Hasso|Guard'
    for j in (12,29,46,66,116,145,173):yield j,'熟','XP'
    for j in (13,30,47):yield j,'攻|受け|仕掛|崩し|槍受け','Atk|Parry|Open|Break|S.Parry'
    for j in (72,92,122,151,323):yield j,'攻|槍受け|受け|仕掛|崩し','Atk|S.Parry|Parry|Open|Break'
    for j in (226,327,349):yield j,'装','E'
    for j in (276,297):yield j,'流派|敵太刀筋|構え|種別|攻撃力|敵構え|装備可能流派',('Style|Foe Cut|Stance|Type|Power|Foe St.|Usable Styles' if j==276 else 'Style|Against|Stance|Type|Power|Against|Usable Styles')
    for j,jp,s in [(52,'平均型','Balanced'),(53,'守り重視','Defense'),(54,'編集方針選択','Set Priority'),(57,'攻め重視','Offense'),
                   (102,'上段|正眼|下段|八相','High|Center|Low|Hasso'),(137,'形 其ノ壱','Form I'),(139,'抜刀術','Draw Skills'),(166,'形 其ノ弐','Form II'),
                   (209,'仲間|敵','Ally|Foe'),(210,'自分','You'),(211,'自分|仲間','You|Ally'),(212,'連携配置図','Combo Positions'),
                   (214,'適陣形|必要人数|必要人物|特殊条件','Formation|Group Size|Ally|Condition'),
                   (239,'未確認','Unseen'),(240,'試技中','Trial'),(241,'演舞中','Demo'),(242,'崩し','Break'),(243,'攻','Atk'),
                   (245,'刀受け','Parry'),(248,'仕掛','Open'),(249,'槍受け','S.Parry'),(272,'編集|入替','Edit|Swap'),(360,'未取得','Locked')]:
        yield j,jp,s

def prepare(write=False):
    from labels import compile_label
    records=[]
    for r,(a,n,g,s) in zip(fields(),text(),strict=True):
        validate(r,s)
        if r['jp'].count('\n')!=s.count('\n') or r['tokens']!=TOKEN.findall(s):raise ValueError(r['id'])
        records.append({**r,'en':s,'status':'reviewed'})
    data=unpack(entry(982))
    desc=list(pictures(data))
    for j,jp,s in artwork():
        _,w,h,t,o,n,*_=desc[j]
        k=f'T982.{j:03}'
        raw=data[o:o+n]
        if len(compile_label(raw,w,h,t,k,s))!=n:raise ValueError(k)
        records.append(dict(id=k,offset=o,w=w,h=h,jp=jp,en=s,status='reviewed',sig=fingerprint(raw)))
    if len(set(r['id'] for r in records))!=len(records):raise ValueError('duplicate')
    for r in records:
        if '--show' in sys.argv or r['id'] in ('E2A5E80','E2A6498','E2CD960','E393F20','E3944C0','T982.137','T982.214'):
            print(r['id'],repr(r['jp']),'->',repr(r['en']))
    print(len(records),'records,',sum(1 for _ in artwork()),'pictures')
    if write:save(EN/'edit_arts.json',records)
if __name__=='__main__':prepare('--write' in sys.argv)
