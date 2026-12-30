"""Versus and Challenge. Keep saved names and ranking records in native form."""
import sys,struct
import numpy as np
from disc import entry,unpack,elf
from records import EN,save,load,DELTA,fixed_fields,fingerprint,cstr,u
from labels import stamp
from tim2 import pictures
from vwf import asm,MISSION
from speakers import FIRST
from estate import ALLY,SHORT

def text():
    yield 0x395130,48,'Choose a fighter for this match.'
    yield 0x395160,112,'Choose Fight, Change fighters or Quit.'
    for a in (0x395400,0x398470):yield a,24,'???? ????'
    boards={r['id']:r['en'] for r in load(EN/'boards.en.json')}
    for i in range(5):
        s=boards[f'E{0x37c1f8+i*8:06X}']
        yield 0x398428+i*8,16 if i==4 else 8,s
    yield 0x3984a0,8,'None'

def fields():
    for r in fixed_fields((a,'trial',n) for a,n,s in text()):
        if 0x398428<=r['addr']<=0x398448:
            idx=(r['addr']-0x398428)//8
            ptr=0x375560+4*idx
            master=0x37c1f8+8*idx
            if u(elf,ptr-DELTA)!=r['addr'] or cstr(elf,master)!=cstr(elf,r['addr']):raise ValueError(ptr)
            r.update(group='trial_title',refs=[ptr],master=f'E{master:06X}')
        yield r

def install(game,rows,locations):
    for r in fields():
        if r['group']!='trial_title':continue
        key=r['id']
        if rows[key]['sig']!=r['sig'] or rows[key]['en']!=rows[r['master']]['en']:raise ValueError(key)
        pos=locations[r['master']]
        struct.pack_into('<I',game,r['refs'][0]-DELTA,pos['address'])
        locations[key]=dict(address=pos['address'],width=pos['width'],refs=r['refs'])

RANK=0x397370
RANK_NAME=0x392a80
def hooks():
    # Match the complete stored name against each family/given pair. Keep
    # custom names and unmatched records intact. Never write to the card.
    # Preserve all nine arguments of the original text renderer.
    routine=asm(RANK,f"""
        lui $t4,0x33
        addiu $t4,$t4,0x100a
        lui $t5,0x39
        addiu $t5,$t5,{FIRST-0x390000}
        move $t6,$t5
        addiu $t7,$zero,176
      next:
        addiu $t6,$t6,6
        move $t8,$a0
        move $t9,$t4
      family:
        lbu $v0,0($t9)
        lbu $v1,0($t8)
        beqz $v0,separator
        addiu $t8,$t8,1
        beq $v0,$v1,family
        addiu $t9,$t9,1
        b advance
        nop
      separator:
        addiu $v1,$v1,-32
        bnez $v1,advance
        addiu $t9,$t4,10
      given:
        lbu $v0,0($t9)
        lbu $v1,0($t8)
        bne $v0,$v1,advance
        addiu $t8,$t8,1
        bnez $v0,given
        addiu $t9,$t9,1
        j {RANK_NAME}
        addiu $t9,$zero,177
      advance:
        addiu $t7,$t7,-1
        bnez $t7,next
        addiu $t4,$t4,58
      render:
        j 0x1e26b0
        nop
    """)
    if RANK+len(routine)>0x397400:raise ValueError('Ranking code')
    # Solo uses the 140-pixel ally spelling. The two co-op columns use
    # compact HUD names. Keep the incoming argument registers untouched.
    matched=asm(RANK_NAME,f"""
        addiu $v0,$zero,0
        andi $t8,$ra,0xffff
        addiu $t8,$t8,{0x10000-0xec3c}
        andi $t8,$t8,0xffff
        bnez $t8,pair
        subu $t9,$t9,$t7
        lui $t4,0x39
        addiu $t4,$t4,{SHORT-0x390000}
      short_name:
        lbu $v1,0($t4)
        beqz $v1,full
        nop
        bne $v1,$t9,short_name
        addiu $t4,$t4,16
        j 0x1e26b0
        addiu $a0,$t4,-15
      pair:
        addiu $t6,$t6,4
      full:
        lhu $v0,0($t6)
        j 0x1e26b0
        addu $a0,$t5,$v0
    """)
    if RANK_NAME+len(matched)>ALLY:raise ValueError('Ranking name code')
    code={RANK:routine,RANK_NAME:matched}
    def change(a,old,new):
        if elf[a-DELTA:a-DELTA+4]!=asm(a,old):raise ValueError(hex(a))
        code[a]=asm(a,new)
    for pc in (0x26ec34,0x26ece4,0x26ed0c):
        change(pc,'jal 0x1e26b0',f'jal {RANK}')
    change(0x268c84,'jal 0x1e26b0',f'jal {MISSION}')
    change(0x267ab8,'addiu $a3,$zero,1','addiu $a3,$zero,0x45')
    for pc in (0x24928c,0x24b57c,0x26a364,0x26c9c0,0x26ca24,0x26e56c,0x26e5cc,0x26e6a4,0x26e778):
        change(pc,'jal 0x1bac70',f'jal {ALLY}')
    return code

FACTIONS='Shinsengumi|Choshu|Satsuma|Tosa|Higo|Others'
def artwork():
    for i in (985,987):
        vs=i==985
        for j in ((2,17,32) if vs else (1,10,25)):yield i,j,'Choosing'
        for j in ((14,29,44) if vs else (22,37)):yield i,j,'Choose Ally'
        for j in ((4,19,34,53) if vs else (12,27)):yield i,j,'W'
        yield i,54 if vs else 38,'HP|STR|AGI'
        yield i,68 if vs else 52,FACTIONS
        yield i,77 if vs else 61,FACTIONS+'|Auto|Slot 1|Slot 2'
        yield i,83 if vs else 67,'Confirm'
    for j in (5,20,35):yield 985,j,'P1 Red|P2 White|CPU White|P1|P2|CPU'
    yield 985,50,'Change|Fight|Quit'
    yield 985,51,'Quit|Fight|Change'
    yield 985,52,'Quit|Fight|Change'
    yield 986,6,'Ranks'
    yield 986,11,'1|2|3|4|5'
    yield 986,36,'Retry|Missions|Fighters|Quit'
    yield 986,43,'Confirm'

PICTURES={(i,j) for i,j,s in artwork()}

# Each team card uses a 160x40 texture. Both rows can use the name's
# 153-pixel span. The stock style row only fits 12 half-width glyphs.
STYLE_ROWS={
    985:[base+3*296*n for base in (0x3510,0x24420,0x45580) for n in range(4)],
    987:[0x1a68,0x1f08]+[base+3*296*n for base in (0x1c220,0x3c7b0) for n in range(4)]}

def widen_styles(data,member):
    for p in STYLE_ROWS[member]:
        if struct.unpack_from('<4I',data,p+24)!=(0,18,108,36):
            raise ValueError(('Fighter style row',member,p))
        struct.pack_into('<I',data,p+32,153)

def rotate(area,s,size,colors,outline=None):
    h,w=area.shape
    temp=np.rot90(area).copy()
    stamp(temp,(0,0,h,w),s,'heading',size,colors,outline)
    area[:]=np.rot90(temp,-1)

def render(i,j,raw,w,h,t,s):
    parts=s.split('|')
    if t==5:
        a=np.frombuffer(raw,'u1').reshape(h,w).copy()
        if (w,h)==(272,168):
            # Six vertical 40x160 plaques. Repeat bare grain from each edge.
            for k,label in enumerate(parts):
                area=a[:160,32+40*k:72+40*k]
                clean=area[:,[1,2,3,4,35,36,37,38]].copy()
                area[:,1:39]=np.tile(clean,(1,5))[:,:38]
                rotate(area,label,21,[80,160,200,224],2)
        elif (w,h)==(144,72):
            a.fill(0)
            for k,label in enumerate(parts):
                x,l=(0,100) if k<3 else (104,36)
                ink=[1,38,235,253,237] if k%3==0 else [1,38,75,147,185]
                stamp(a,(x,24*(k%3),l,24),label,'heading',18,ink,43)
        else:raise ValueError((i,j,w,h))
        return a.tobytes()
    if t!=4:raise ValueError((i,j,t))
    packed=np.frombuffer(raw,'u1').reshape(h,w//2)
    a=np.empty((h,w),'u1')
    a[:,::2]=packed&15
    a[:,1::2]=packed>>4
    if (w,h)==(160,160):
        a.fill(0)
        boxes=[(32*k,0,32) for k in range(5)]+[(0,80,32),(32,80,32),(64,80,48),(112,80,48)]
        for (x,y,l),label in zip(boxes,parts,strict=True):
            rotate(a[y:y+80,x:x+l],label,18,[15,12,9,6,3,1])
    elif (w,h)==(192,24):
        a[:,160:]=0
        stamp(a,(160,0,23,24),s,'heading',18,[8,10,12,14,15],5)
    elif w==136 and h in (32,128):
        for k,label in enumerate(parts):
            area=a[32*k:32*k+32]
            # Sample the unlettered ends of the Confirm plate. Avoid repeating the studs.
            if j==36:
                original=unpack(entry(986))
                o,n=list(pictures(original))[43][4:6]
                tile=np.frombuffer(original[o:o+n],'u1').reshape(32,68)
                clean=np.stack((tile&15,tile>>4),axis=2).reshape(32,136)
            else:clean=area.copy()
            for x in range(18,116):
                sample=24+abs((x-18)%26-13)
                area[5:26,x]=clean[5:26,sample if x<67 else 133-sample]
            stamp(area,(16,4,102,24),label,'heading',18,[7,10,12,14,15],1)
    elif i==985 and j in (50,51,52):
        # The two triangular cursor highlights split the same words as the
        # opaque 138px button. Reuse its mask and keep the transparent corners.
        for k,label in enumerate(parts):
            area=a[32*k:32*k+29]
            canvas=np.zeros((29,138),'u1')
            for x in range(138):
                sample=18+abs(x%12-6)
                canvas[:,x]=area[:,sample if j!=50 else 83-sample]
            canvas[5:25,18:120]=np.clip(canvas[5:25,18:120],8,14)
            stamp(canvas,(16,2,106,25),label,'heading',18,[7,5,4,3,1],14)
            if j==52:area[4:25,18:120]=canvas[4:25,18:120]
            else:
                span=canvas[:,54:] if j==50 else canvas[:,:84]
                target=area[:,:84]
                mask=target>0
                mask[:4]=False
                mask[25:]=False
                if j==50:mask[:,66:]=False
                else:mask[:,:18]=False
                target[mask]=span[mask]
    elif (i,j)==(986,11):
        a.fill(0)
        for (y,end),label in zip([(0,12),(12,29),(30,53),(53,70),(70,94)],parts,strict=True):
            stamp(a,(0,y,30,end-y),label,'compact',18,[7,6,3,2,1],8)
    else:
        a.fill(0)
        if (w,h)==(112,32):stamp(a,(0,0,w,h),s,'heading',21,[2,11,7,5,1])
        elif (w,h)==(152,32):stamp(a,(0,0,w,h),s,'heading',21,[7,5,3,2,1])
        elif (w,h)==(64,32):stamp(a,(0,0,w,h),s,'heading',19,[8,10,12,14,15],6)
        elif (w,h)==(48,72):
            for k,label in enumerate(parts):stamp(a,(0,k*24,48,24),label,'heading',17,[7,6,4,2,1],9)
        else:raise ValueError((i,j,w,h))
    return (a[:,::2]|(a[:,1::2]<<4)).tobytes()

def prepare(write):
    rows=[]
    for r,(addr,n,s) in zip(fields(),text(),strict=True):
        if (len(s)>=n and not r['refs']) or r['tokens']:raise ValueError(r['id'])
        print(r['id'],r['jp'],s)
        rows.append({**r,'en':s,'status':'reviewed'})
    cache={i:unpack(entry(i)) for i in (985,986,987)}
    for i,j,s in artwork():
        d=cache[i]
        _,w,h,t,o,n,*_=list(pictures(d))[j]
        raw=d[o:o+n]
        data=render(i,j,raw,w,h,t,s)
        if len(data)!=n or data==raw:raise ValueError((i,j))
        rows.append(dict(id=f'T{i}.{j:03}',offset=o,w=w,h=h,sig=fingerprint(raw),en=s,status='reviewed'))
    print(len(rows),'records,',len(hooks()),'code regions')
    if write:save(EN/'trials.json',rows)

if __name__=='__main__':prepare('--write' in sys.argv)
