"""Indexed glyph compiler. Rectangles are local to the given TIM2 picture."""
from noto import face as noto_face
from PIL import Image
import numpy as np
def mask(text,w,h,face,size):
    for pt in range(size,8,-1):
        scale=4 if pt<=12 else 1
        m=noto_face(face,pt*scale).getmask(text,mode='L')
        mw,mh=[(v+scale-1)//scale for v in m.size]
        if mw<=w-2 and mh<=h-2:break
    else:raise ValueError((text,w,h))
    a=np.zeros((h,w),dtype=int)
    x,y=(w-mw)//2,(h-mh)//2
    if scale>1 and mw and mh:
        m=Image.frombytes('L',m.size,bytes(m)).resize((mw,mh),Image.Resampling.LANCZOS)
    a[y:y+mh,x:x+mw]=np.array(m).reshape(mh,mw)
    return a
def stamp(buf,box,text,face,size,fg,outline=None):
    x,y,w,h=box
    area=buf[y:y+h,x:x+w]
    assert area.shape==(h,w)
    a=mask(text,w,h,face,size)
    if outline!=None:
        b=np.pad(a,1)
        border=np.maximum.reduce([b[i:i+h,j:j+w] for i in range(3) for j in range(3)])
        area[border>48]=outline
    if isinstance(fg,list):
        use=a>=24
        area[use]=np.array(fg)[a[use]*(len(fg)-1)//255]
    else:area[a>=114]=fg
# HQ sprites share artwork across Story and other modes.
HELP={15,16,17,18,19,20,21,22,23,24,120,122,123,124,125,146,147,148,149,150,151,152,153,154}
# Text-only intervals. Keep all PS2 button icons and their outlines intact.
PROMPTS={
    25:[(214,248)],46:[(44,126),(144,185),(203,232)],
    47:[(21,62),(80,121),(139,168)],48:[(34,64)],49:[(39,121),(139,168)],
    75:[(45,127),(147,188),(208,249),(267,296)],
    76:[(41,123),(143,212),(232,288)],
    78:[(42,124),(144,185),(205,246),(264,305),(323,352)],
    108:[(75,117),(135,168)],128:[(34,64)],
    156:[(23,143),(182,264),(299,328)],157:[(35,64)],159:[(19,120)]
}
def headquarters(data,group,j,strings):
    h,w=data.shape
    if group==983 and j==12:
        data.fill(0)
        for x,s in zip(range(0,300,30),strings,strict=True):
            stamp(data,(x,0,30,32),s,'heading',21,[12,10,8,5,3,1])
        return
    if group==983 and j==17:
        # Keep all ten digits and the slash in the same atlas.
        data[:,140:200]=0
        stamp(data,(140,0,60,24),strings[0],'compact',17,[8,7,4,2,3,14])
        return
    if group==964 and j in PROMPTS:
        for (x,end),s in zip(PROMPTS[j],strings,strict=True):
            data[:,x:end]=0
            stamp(data,(x,0,end-x,16),s,'compact',14,[10,9,8,7,6,5],11)
        return
    if ((group in (976,1061) and 8<=j<=13) or (group==980 and j in (73,74))
            or (group==983 and 39<=j<=44) or (group==982 and 187<=j<=192)):
        assert (w,h)==(144,40)
        for x in range(22,122):
            data[7:32,x]=data[7:32,18+x%4 if x<72 else 122+x%4]
        stamp(data,(18,7,108,25),strings[0],'heading',20,[7,10,12,14,15],1)
        return
    data.fill(0)
    if group==983 and j==53:
        for (x,l),s in zip([(0,38),(38,38),(76,20),(96,40)],strings,strict=True):
            stamp(data,(x,0,l,24),s,'compact',16,[5,8,12,14,15],2)
    elif group==980 and j==35:
        for (x,l),s in zip([(0,18),(18,18),(36,36)],strings,strict=True):
            stamp(data,(x,0,l,24),s,'heading',18,[8,10,12,14,15],6)
    elif group==980 and j in (51,62,67):
        assert (w,h)==(112,144)
        # Last cell is the Japanese counter for people. English needs no suffix.
        boxes=[(x,y,48,24) for y in (0,24,48) for x in (0,56)]
        boxes.extend([(0,72,48,24),(0,96,80,24),(88,96,24,24),(0,120,80,24)])
        for box,s in zip(boxes,strings,strict=True):
            stamp(data,box,s,'compact',18,[7,6,5,4,3,2,1],9)
    elif group==964 and j in HELP:
        assert h==24
        stamp(data,(1,0,w-2,h),strings[0],'compact',19,[3,5,6,7],2)
    elif group==983 and j==4:
        stamp(data,(1,0,w-2,h),strings[0],'heading',26,list(range(16)))
    else:
        size=24 if h>=32 else 18
        stamp(data,(1,0,w-2,h),strings[0],'compact' if w<=48 else 'heading',
              size,[8,10,12,14,15],6)
# Identical indexed pictures embedded in separate mode/scene members.
COPIES={(1395,0):(973,14),(1396,0):(973,4),(991,5):(970,5),(991,13):(970,14),
        (1392,7):(970,80),(1393,7):(970,80)}
for group,j,targets in [(1156,4,[4,21,38,80,130,159,183]),(1153,8,[14,31,48]),
                        (1152,8,[79,129,158,182]),(1150,4,[101]),(1151,8,[334])]:
    for target in targets:COPIES[982,target]=(group,j)
for start,group,indices in [(256,1150,[3,1,2,0,4,5,8,6,7]),
                            (278,1151,[10,1,2,3,4,5,6,7,8,0]),
                            (299,1151,[10,1,2,3,4,5,6,7,8,0])]:
    for offset,j in enumerate(indices):COPIES[982,start+offset]=(group,j)

def compile_label(raw,w,h,t,key,text):
    if key=='T988.000':
        if (w,h,t,text)!=(400,64,4,'Day'):raise ValueError(key)
        packed=np.frombuffer(raw,'u1').reshape(h,w//2).copy()
        label=np.zeros((64,100),dtype='u1')
        stamp(label,(4,1,88,57),text,'heading',43,list(range(16)))
        packed[:,150:]=label[:,::2]|(label[:,1::2]<<4)
        return packed.tobytes()
    from mode_labels import SHARED as mode_copies,BUTTONS
    group,j=map(int,key[1:].split('.'))
    group,j=mode_copies.get((group,j),(group,j))
    if group==993:
        from legend_menu import SHARED
        if j in SHARED:group,j=964,SHARED[j]
    if (group,j)==(981,40):group,j=1145,8
    group,j=COPIES.get((group,j),(group,j))
    strings=text.split('|')
    if group==982 and not 187<=j<=192:
        from art_labels import compile_art
        return compile_art(raw,w,h,t,j,strings)
    if group==970 and j in (47,48,49):
        assert (w,h,t)==(256,64,5)
        # Stretch just the outer glow. Neither side contains original text.
        original=np.frombuffer(raw,'u1').reshape(h,w)
        x=np.minimum(np.arange(w),np.arange(w)[::-1])
        src=(x*46//128).clip(0,45)
        data=original[:,src].copy()
        stamp(data,(6,0,w-12,h),text,'heading',29,[92,64,32,8,1],255)
        return data.tobytes()
    if (group,j)==(984,19):
        assert (w,h,t)==(64,160,5)
        data=np.frombuffer(raw,'u1').reshape(h,w).copy()
        data[4:116,31:62]=data[4:116,31:62].clip(0,80)
        strip=np.zeros((28,108),dtype='u1')
        stamp(strip,(0,0,108,28),text,'heading',22,[185,230,240,247,252],21)
        area=data[6:114,32:60]
        ink=np.rot90(strip,-1)
        area[ink>0]=ink[ink>0]
        return data.tobytes()
    if group==981 and j==84:
        assert (w,h,t)==(136,40,5)
        data=np.zeros((h,w),dtype='u1')
        stamp(data,(1,0,w-2,h),text,'heading',25,[75,135,180,210,237,255],67)
        return data.tobytes()
    if t==5:
        assert group==962 and (w,h)==(256,56)
        # Keep the original plaque silhouette and all nine highlight palettes.
        # Repeat clean strips of the plaque grain under the new lettering.
        data=np.frombuffer(raw,'u1').reshape(h,w).copy()
        grain=data.astype(int)
        for x in range(87,214):
            left=grain[9:40,86-abs((x-87)%18-9)].clip(164,220)
            right=grain[9:40,214+abs((x-87)%20-10)].clip(170,220)
            weight=(x-87)/127
            mix=(1-weight)*left+weight*right
            data[9:40,x]=np.clip(mix+16*np.sin(weight*3.14),158,219)
        stamp(data,(73,8,156,34),text,'heading',24,[185,203,224,235,241,246,251,255],153)
        return data.tobytes()
    data=np.empty((h,w),dtype='u1')
    packed=np.frombuffer(raw,'u1').reshape(h,w//2)
    data[:,::2]=packed&15
    data[:,1::2]=packed>>4
    specs=[]
    if group==1145:
        assert (w,h,t)==(208,280,4)
        data.fill(0)
        family,given=text.split()
        # Center two lines within the original ink area above the portraits.
        for y,s in [(12,family),(58,given)]:
            stamp(data,(20,y,186,50),s,'heading',40,[2,9,11,12,13,14,15],1)
    elif group in (994,995):
        if (group,j) in BUTTONS:
            for (x,end),s in zip(BUTTONS[group,j],strings,strict=True):
                data[:,x:end]=0
                stamp(data,(x,0,end-x,16),s,'compact',14,[10,9,8,7,6,5],11)
        else:
            data.fill(0)
            if j==23:stamp(data,(1,0,w-2,h),text,'compact',19,[3,5,6,7],2)
            else:stamp(data,(1,0,w-2,h),text,'heading',23 if h==40 else 18,[7,6,4,3,2,1],9)
    elif group==993:
        data.fill(0)
        if j in (26,73,74):
            stamp(data,(1,0,w-2,h),text,'compact',19,[3,5,6,7],2)
        elif j in (19,46,64):
            stamp(data,(1,0,w-2,h),text,'heading',24 if h==40 else 18,[8,10,12,14,15],6)
        else:raise ValueError(key)
    elif group==989:
        data.fill(0)
        if j==16:
            if len(strings)!=53:raise ValueError(key)
            for i,s in enumerate(strings[:50]):
                if s:stamp(data,(22*(i%10),22*(i//10),22,22),s,'compact',17,[1,1,2,3])
            for i,s in enumerate(strings[50:]):
                stamp(data,(48*i,110,48,22),s,'compact',17,[1,1,2,3])
        else:
            # Both highlight and inactive palettes share the same plane.
            strip=np.zeros((68,h),dtype='u1')
            stamp(strip,(9,0,h-18,68),text,'heading',48,[8,10,12,14,15],5)
            x=7 if j==3 else 45
            data[:,x:x+68]=np.rot90(strip,-1)
    elif group==970:
        if j==5:
            data[:,135:]=0
            stamp(data,(135,0,33,16),text,'compact',14,[6,8,10,12,15],1)
        else:
            data.fill(0)
            if j==14:stamp(data,(0,0,w,h),text,'heading',23,[8,6,4,2,1],10)
            elif j==22:
                boxes=[(x,y,b,24) for y in [0,24,48] for x,b in [(0,88),(88,60)]]
                for box,s in zip(boxes,strings,strict=True):
                    stamp(data,box,s,'heading',17,[6,5,3,2,1],9)
            elif j!=46:
                stamp(data,(0,0,w,h),text,'heading',19,list(range(15,0,-1)))
    elif group==973:
        data.fill(0)
        # Choose the opaque foreground indices separately for each banner.
        colors={0:[12,8,3,1,10,15],1:[1,3,5,8,12,15],2:[15,10,4,3,9,13],
                3:[12,11,8,4,10,15],4:[10,6,3,1,9,14],12:[5,7,10,1,11,15],
                13:[8,7,4,1,11,15],14:[1,2,3,6,10,15],15:[12,6,3,1,11,15],
                16:[14,4,7,1,9,15],17:[10,6,3,1,9,13]}
        stamp(data,(2,0,w-4,h),text,'heading',46,colors[j])
    elif group==1149 or (group in (963,981,986) and j==4):
        data.fill(0)
        strip=np.zeros((w,h),dtype='u1')
        stamp(strip,(4,0,h-8,w),text,'heading',35,[9,11,12,14,15],1)
        data[:]=np.rot90(strip,-1)
    elif group==1150:
        data.fill(0)
        stamp(data,(0,0,w,h),text,'heading',19,[6,9,11,13,14,15],5)
    elif group==1151:
        data[3:21,2:22]=3
        stamp(data,(1,2,22,20),text,'compact',12,[7,10,12,14,15])
    elif group in (1152,1153,1156):
        data.fill(0)
        strip=np.zeros((w,h),dtype='u1')
        stamp(strip,(0,0,h if group!=1156 else 48,w),text,'heading' if group!=1156 else 'compact',
              25 if group!=1156 else 17,[10,13,15,8,6,4,2,1],15)
        data[:]=np.rot90(strip,-1)
    elif (group,j)==(968,2):
        # Restore the two rules behind the old letters from the left margin.
        data[3:33,12:117]=data[3:33,11:12]
        stamp(data,(12,5,105,26),text,'heading',22,[8,7,6,4,3,2,1],0)
    elif group==971:
        data.fill(0)
        if j in (2,15):
            if len(strings)!=11:raise ValueError(key)
            for i,s in enumerate(strings):
                stamp(data,(32*(i%4)+1,32*(i//4)+2,30,28),s,
                      'heading' if i>=9 else 'compact',24 if i>=9 else 15,[7,5,3,2,1],10)
        elif j==3:stamp(data,(0,0,16,14),text,'compact',10,[7,5,3,2,1],9)
        elif j in (5,7):stamp(data,(0,0,w,h),text,'compact',17,[8,6,4,2,1],10)
        elif j==29:stamp(data,(0,0,w,h),text,'compact',18,[3,4,5,6,7],1)
        else:raise ValueError(key)
    elif (group,j) in ((963,58),(981,63)):
        assert (w,h)==(32,120)
        data.fill(0)
        strip=np.zeros((w,h),dtype='u1')
        stamp(strip,(0,0,h,w),text,'heading',24,[6,7,9,11,14],1)
        data[:]=np.rot90(strip,-1)
    elif group==963 and j in (10,11,19):
        data.fill(0)
        if j==10:
            boxes=[(0,20*k,40,20) for k in range(4)]+[(40,0,40,20)]
            boxes+=[(40+20*(k%2),20+20*(k//2),20,20) for k in range(4)]
            ink=[8,6,4,2,1]
        elif j==11:
            boxes=[(0,0,80,20),(0,20,40,20),(40,20,40,20),(0,40,44,20)]
            ink=[3,7,10,12,14]
        else:
            boxes=[(0,k*22,64,20) for k in range(5)]
            ink=[1,2,3,3]
        for box,s in zip(boxes,strings,strict=True):
            stamp(data,box,s,'compact' if j==10 or box[2]<60 else 'heading',18,ink)
    elif group==963 and j in (35,36,37):
        data.fill(0)
        stamp(data,(1,0,w-2,h),text,'heading',20,[8,11,12,14,15],6)
    elif (group,j)==(963,38):
        for x in range(3,76):
            data[2:21,x]=data[2:21,73+x%3].clip(6,8)
        stamp(data,(3,1,73,21),text,'compact',17,[10,12,13,14,15],4)
    elif (group,j)==(984,13):
        assert (w,h)==(136,72)
        for k,s in enumerate(strings):
            y=k*24
            for x in range(18,116):
                data[y+2:y+22,x]=data[y+2:y+22,15+x%3 if x<70 else 116+x%3]
            stamp(data,(16,y,102,24),s,'heading',17,[2,4,6,9,11],1)
    elif (group,j) in ((984,24),(997,19),(997,12)):
        for x,s in zip([214] if j==12 else [23,82],strings,strict=True):
            data[:,x:x+30]=0
            stamp(data,(x,0,30,16),s,'compact',14,[10,9,8,7,6,5],11)
    elif group==997 and j==14:
        data.fill(15)
        stamp(data,(0,0,w,h),text,'heading',25,[6,9,11,13,14],3)
    elif group==997 and 15<=j<=18:
        data.fill(0)
        stamp(data,(1,0,w-2,h),text,'compact',19,[3,5,6,7],2)
    elif group in (976,980,982,983,1061) or (group==964 and j not in (92,93,94,95,99,100,101,102,74,77,127,158)):
        headquarters(data,group,j,strings)
    elif group in (1147,1148,1159) or (group,j) in [(981,20),(981,21),(981,5),(963,5)]:
        assert (w,h) in [(240,40),(88,32),(224,32)]
        data.fill(0)
        stamp(data,(1,0,w-2,h),text,'heading',25 if w==240 else 21,[8,10,12,14,15],6)
    elif group==981 and j in (8,44):
        data.fill(0)
        for k,s in enumerate(strings):
            stamp(data,(0,24*k,w,24),s,'heading',18,[6,5,4,3,2,1],9)
    elif group==981 and j==91:
        data.fill(0)
        for k,s in enumerate(strings):
            stamp(data,(0,24*k,w,24),s,'heading',17,[6,9,12,14,15],2)
    elif group==981 and j==101:
        for y,s in zip((0,24),strings,strict=True):
            for x in range(19,114):
                data[y+2:y+22,x]=data[y+2:y+22,14+x%4 if x<66 else 114+x%4]
            stamp(data,(14,y,104,24),s,'heading',17,[2,5,8,10,11],1)
    elif group==981 and j in (13,14,15,18):
        for x in range(22,122):
            data[7:32,x]=data[7:32,18+x%4 if x<72 else 122+x%4]
        stamp(data,(18,7,108,25),text,'heading',20,[7,10,12,14,15],1)
    elif (group,j) in [(981,68),(981,78),(963,63),(963,73)]:
        for x in range(20,115):
            data[5:27,x]=data[5:27,17+x%3 if x<68 else 115+x%2]
        stamp(data,(16,4,102,24),text,'heading',18,[7,10,12,14,15],1)
    elif (group,j) in [(981,75),(981,76),(981,77),(963,70),(963,71),(963,72)]:
        # The heading is a separate vertical texture at the right edge of the paper.
        data.fill(0)
        strip=np.zeros((w,h),dtype='u1')
        stamp(strip,(0,0,h,w),text,'heading',22,[9,7,5,3,1])
        data[:]=np.rot90(strip,-1)
    elif group==996 and j in [13,14]:
        data.fill(15)
        stamp(data,(1,2,w-2,32),text,'heading',22,[6,8,10,12,13,14],5)
    elif group==996 and j in [15,16,17]:
        data.fill(0)
        stamp(data,(0,0,w,18),text,'compact',16,[3,5,6,7],2)
    elif group==996 and j==19:
        for x,l,s in zip([45,174,232,291],[100,31,30,29],strings,strict=True):
            data[:,x:x+l]=0
            stamp(data,(x,0,l,16),s,'compact',14,[10,9,8,7,6,5],11)
    elif group in (964,996):
        if j==99:
            data.fill(0)
            for box,s in zip([(0,0,44,24),(44,0,44,24),(0,24,88,24)],strings,strict=True):
                stamp(data,box,s,'heading',17,[6,5,4,3,2,1],9)
        elif j in (92,93,94,95):
            step=h//len(strings)
            for k,s in enumerate(strings):
                y=k*step
                data[y:y+step]=0
                stamp(data,(0,y,w,step),s,'heading',23 if j==92 else 18,
                      [6,5,4,3,2,1] if j==92 else [9,11,13,14,15],9 if j==92 else 6)
        else:
            for x,s in zip([17] if w==48 else [23,82],strings,strict=True):
                data[:,x:x+30]=0
                stamp(data,(x,0,30,16),s,'compact',14,[10,9,8,7,6,5],11)
    elif j==2:
        for k,s in enumerate(strings):
            y=k*24
            for x in range(21,113):
                data[y+1:y+23,x]=data[y+1:y+23,18 if x<66 else 115]
            stamp(data,(13,y,108,24),s,'heading',18,[2,4,6,8,10],1)
    elif j in [3,8,11]:
        specs=[(8,y,104,24) for y in range(0,168,24)]+[(0,168,32,24),(88,168,32,24),
            (128,0,88,24)]+[(136,y,72,24) for y in range(24,120,24)]+[(128,120,40,24),(176,120,40,24),(128,144,40,24)]
    elif j==20:
        specs=[(x,y,88,24) for y in range(0,96,24) for x in (0,88,176)]
    elif 24<=j<=27:
        for x in range(20,124):
            data[7:32,x]=data[7:32,15+(x%4)]
        stamp(data,(20,6,104,26),text,'heading',21,[6,8,10,13,15],1)
    else:raise ValueError(key)
    if specs:
        for box,s in zip(specs,strings,strict=True):
            x,y,l,b=box
            data[y:y+b,x:x+l]=0
            stamp(data,box,s,'compact',17,list(range(15,0,-1)))
    return (data[:,::2]|(data[:,1::2]<<4)).tobytes()
