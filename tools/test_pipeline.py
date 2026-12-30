"""Offline, read-only regression tests on the supplied SLPM-65813 disc."""
import unittest,struct
from disc import entry,unpack,elf,dat,files,hdr
from archive import encode,repack
from records import ui,join,split,DELTA,cardrefs,GROUPS,ROOT,load
from inspect_game import messages,relocate
from build import translations,plan,exe
from vwf import BASE,hooks,dialogue_width,pixels
from scene import wrap
class Game(unittest.TestCase):
    def test_proportional_layout(self):
        import boards,trials
        from vwf import asm,CENTER
        patches=hooks()
        self.assertEqual(patches[0x1e2bf4],asm(0x1e2bf4,f'j {CENTER}\nlw $v1,0x110($sp)'))
        self.assertLessEqual(CENTER+len(patches[CENTER]),0x3975e0)
        self.assertLessEqual(boards.ROTATE+len(boards.hooks()[boards.ROTATE]),trials.RANK)
        self.assertLessEqual(trials.RANK+len(trials.hooks()[trials.RANK]),BASE)
        self.assertEqual(boards.extent('ill'),dialogue_width('il')+11)
        self.assertLess(boards.extent('ill'),boards.extent('WWW'))

    def test_recycled_slot_surfaces(self):
        import estate
        from vwf import asm
        from records import cstr
        patches=estate.hooks(translations())
        self.assertEqual(patches[0x1e8688],asm(0x1e8688,'j 0x1e8730\nnop'))
        self.assertEqual(patches[0x245660],patches[0x245690])
        self.assertEqual(patches[0x245660],asm(0x245660,'jal 0x1e86e0'))
        self.assertLessEqual(0x1e8690+len(patches[0x1e8690]),0x1e86e0)
        self.assertLessEqual(0x1e86e0+len(patches[0x1e86e0]),0x1e8730)
        from tim2 import pictures
        textures=list(pictures(unpack(entry(979))))
        for surface in range(54,69):
            blank=cstr(elf,0x39536c if 59<=surface<=63 else 0x395360)
            self.assertLessEqual(len(blank)//2*18,textures[surface-16][1])

    def test_noto_advances(self):
        import noto
        table=hooks()[BASE]
        self.assertEqual(len(table),160)
        for member,role,size,shift,minimum,maximum in (
                (1166,'menu',16,0,4,10),(1167,'dialogue',19,4,5,11)):
            f=noto.face(role,size)
            for code in range(32,127):
                ch=chr(code)
                step=(table[159 if code==32 else code-32]>>shift)&15
                self.assertEqual(step,max(minimum,min(maximum,round(f.getlength(ch)))),ch)
                self.assertEqual(step,(pixels if member==1166 else dialogue_width)(ch))
        self.assertEqual(table[0],0xb9)
        self.assertEqual(table[95:159],bytes([0xb9])*64)
        self.assertEqual(pixels('No PS2 memory card'),138)
        self.assertEqual(dialogue_width("I can't just stand by and watch you all go!"),342)
        self.assertLess(dialogue_width('ill'),dialogue_width('WWW'))

    def test_noto_ps2_sample_order(self):
        import numpy as np
        import noto
        # Decode the two split samples exactly as the renderer does.
        for level in range(8):
            row=np.full((1,18),level,dtype=int)
            data=noto.pack_rows(row,3,7)
            for off in (0,3):
                a,b,c=data[off:off+3]
                self.assertEqual([(a&7),(a>>3)&7,((a>>6)<<1)|(b&1),
                                  (b>>1)&7,(b>>4)&7,((b>>7)<<2)|(c&3),
                                  (c>>2)&7,c>>5],[level]*8)

    def test_noto_cells(self):
        import noto
        from vwf import width
        from disc import u
        self.assertEqual(noto.face('body',16).getname()[0],'Noto Sans')
        for member,(size,bits,pitch,baseline) in noto.CELLS.items():
            original=unpack(entry(member))
            output=noto.render(member,original)
            restored=bytearray(output)
            stride=size*pitch
            start=u(original,4)+24
            boxes=u(original,8)
            distinct=set()
            for i in range(1,95):
                ch=chr(i+32)
                a=start+i*stride
                b=boxes+i*6
                cells=output[a:a+stride]
                distinct.add(cells)
                points=[]
                for y in range(size):
                    row=int.from_bytes(cells[y*pitch:(y+1)*pitch],'little')
                    self.assertEqual(row>>(bits*(size//2)),0,ch)
                    points.extend((x,y) for x in range(size//2) if (row>>(x*bits))&((1<<bits)-1))
                self.assertTrue(points,ch)
                xs,ys=zip(*points)
                self.assertEqual(list(output[b:b+4]),[min(xs),min(ys),max(xs)+1,max(ys)+1])
                self.assertLess(max(xs),noto.advance(member,ch),ch)
                restored[a:a+stride]=original[a:a+stride]
                restored[b:b+4]=original[b:b+4]
            self.assertEqual(bytes(restored),original)
            self.assertEqual(len(distinct),94)
            packed=repack(member,output)
            self.assertLessEqual(len(packed),hdr(member)[2]*2048)
            self.assertEqual(unpack(packed),output)

    def test_settings_ticker(self):
        rows=translations()
        settings=[r['id'] for r in ui() if r['group']=='settings']
        self.assertTrue({'E397D90','E397F10','E398040'}<=set(settings))
        for key in settings:
            line=rows[key]['en']
            self.assertLessEqual(len(line),39,key)
            self.assertLessEqual(pixels(line),330,key)

    def test_demo_panels(self):
        import demo_panels as demo
        from build import art
        from tim2 import pictures
        tr=translations()
        self.assertEqual(len(demo.TEXT),18)
        for i in sorted({i for i,j in demo.TEXT}):
            src=unpack(entry(i))
            rows={k:v for k,v in tr.items() if k.startswith(f'T{i}.') and (i,int(k.split('.')[1])) in demo.TEXT}
            edited,_=art(src,rows)
            restored=bytearray(edited)
            for j,(_,w,h,t,o,n,pal,c) in enumerate(pictures(src)):
                if (i,j) not in demo.TEXT:continue
                self.assertEqual(demo.TEXT[i,j],tr[f'T{i}.{j:03}']['en'])
                end=o+w*h
                self.assertNotEqual(src[o:end],edited[o:end])
                if i==1062:self.assertEqual(src[o+93*w:o+313*w],edited[o+93*w:o+313*w])
                restored[o:end]=src[o:end]
            self.assertEqual(bytes(restored),src)

    def test_legacy_planes(self):
        import legacy_ui as lu
        from build import art
        from tim2 import pictures
        tr=translations()
        self.assertEqual(len(lu.TEXT),21)
        for i in sorted({i for i,j in lu.TEXT}):
            src=unpack(entry(i))
            rows={k:r for k,r in tr.items() if k.startswith(f'T{i}.') and (i,int(k.split('.')[1])) in lu.TEXT}
            edited,_=art(src,rows)
            restored=bytearray(edited)
            for j,(_,w,h,t,o,n,pal,c) in enumerate(pictures(src)):
                if (i,j) not in lu.TEXT:continue
                end=o+w*h//2
                self.assertNotEqual(src[o:end],edited[o:end])
                if i>=1080 and j==5:
                    for row in range(h):
                        for x,l in [(0,8),(29,8),(58,8)]:
                            p=o+row*84+x
                            self.assertEqual(src[p:p+l],edited[p:p+l])
                restored[o:end]=src[o:end]
            self.assertEqual(bytes(restored),src)

    def test_end_card_contrast(self):
        from build import art
        from tim2 import pictures,preview
        raw=unpack(entry(974))
        key='T974.018'
        data,_=art(raw,{key:translations()[key]})
        pic=preview(data,list(pictures(data))[18])
        # Both lines need bright ink in the original CLUT.
        for y in (14,84):
            hist=pic.crop((0,y,pic.width,y+70)).histogram()
            self.assertGreater(sum(hist[85:]),1000)

    def test_extra_labels(self):
        import extra_labels as el
        from build import art
        from tim2 import pictures
        tr=translations()
        self.assertEqual(len(el.TEXT),26)
        self.assertEqual(''.join(el.TEXT[1275,j] for j in (0,2,6,3)),'DONE')
        self.assertEqual(''.join(el.TEXT[1275,j] for j in (1,4,5,7)),'DONE')
        def plane(i,j):
            raw=unpack(entry(i))
            _,w,h,t,o,n,*_=list(pictures(raw))[j]
            k=f'T{i}.{j:03}'
            d,_=art(raw,{k:tr[k]})
            self.assertNotEqual(raw[o:o+n],d[o:o+n])
            self.assertEqual(raw[:o]+raw[o+n:],d[:o]+d[o+n:])
            return d[o:o+n]
        for key in el.TEXT:plane(*key)
        self.assertEqual(plane(978,6),plane(963,11))
        self.assertEqual(plane(1274,7),plane(1391,7))
        for j in (3,13,28):
            self.assertEqual(plane(987,j),plane(985,5)[:144*48])
        for i,j in ((985,76),(987,60)):
            b=plane(i,j)
            for x,y in [(240,0),(160,72)]:
                for dy in range(64):
                    p=(y+dy)*156+x//2+21
                    self.assertFalse(any(b[p:p+15]))

    def test_event_targets(self):
        import event_names as en
        from tim2 import pictures
        import captions,speakers
        tr=translations()
        targets=en.check(tr)
        self.assertEqual(targets[54],(1388,488,'Chiba Sanako','Ko-Chiba'))
        self.assertEqual(len(targets),169)
        game,_=exe(tr)
        for a,b in en.hooks().items():
            self.assertEqual(game[a-DELTA:a-DELTA+len(b)],b)
        self.assertLessEqual(captions.DRAW+len(captions.hooks()[captions.DRAW]),en.FONT)
        self.assertLessEqual(en.END,speakers.FIRST)
        for i in range(1383,1392):
            d=unpack(entry(i))
            pics=list(pictures(d))
            for j in (0,1,3,4):
                _,w,h,t,o,n,pal,c=pics[j]
                self.assertEqual((w,h,t,n),(24,136 if j in (0,3) else 192,4,h*12))
                self.assertEqual(list(d[o+n+3:o+n+16:4]),[0,26,80,128])
        for i,target,name,team in targets.values():
            self.assertTrue(any(en.plane(name,192)))
            self.assertTrue(any(en.plane(team,136)))
        with self.assertRaises(ValueError):en.plane('W'*24,192)

    def test_event_art(self):
        from build import art
        from event_art import PICTURES
        from tim2 import pictures
        records=translations()
        self.assertEqual(len(PICTURES),69)
        for i in sorted({i for i,j in PICTURES}):
            rows={f'T{i}.{j:03}':records[f'T{i}.{j:03}'] for k,j in PICTURES if i==k}
            src=unpack(entry(i))
            d,loc=art(src,rows)
            self.assertEqual(len(d),len(src))
            self.assertEqual(set(loc),set(rows))
            restored=bytearray(d)
            for j,(_,w,h,t,o,n,pal,c) in enumerate(pictures(src)):
                if (i,j) not in PICTURES:continue
                self.assertEqual(PICTURES[i,j],rows[f'T{i}.{j:03}']['en'])
                self.assertNotEqual(src[o:o+n],d[o:o+n])
                self.assertTrue(any(d[o:o+n]))
                restored[o:o+n]=src[o:o+n]
            self.assertEqual(bytes(restored),src)
            packed=repack(i,d)
            self.assertLessEqual(len(packed),hdr(i)[2]*2048)
            self.assertEqual(unpack(packed),d)

    def test_secondary_displays(self):
        import archive_extras as extra
        from records import cstr
        rows=translations()
        game,loc=exe(rows)
        ptr=struct.unpack_from('<12I',game,0x3546f0-DELTA)
        self.assertEqual(list(ptr),sorted(set(ptr)))
        for a,s in zip(ptr,extra.OPTIONS):
            self.assertLessEqual(len(s),10)
            self.assertTrue(extra.SETTINGS<=a<0x3930c8 and a%4==0)
            self.assertEqual(cstr(game,a),s.encode())
        for level in range(11):
            a=0x3544a0+25*level
            meter=cstr(game,a).decode('cp932')
            self.assertEqual(meter,'－'+'■'*level+'　'*(10-level)+'＋')
            self.assertEqual(cstr(game,a)[2:-2],cstr(elf,a)[2:-2])
        invalid={**rows,'E393070':{**rows['E393070'],'en':'Blade Clash'}}
        with self.assertRaises(ValueError):extra.options(bytearray(elf),invalid)
        for a,(n,s) in extra.FIXED.items():
            self.assertEqual(cstr(game,a),s.encode())
            self.assertLess(len(s),n)
        self.assertEqual(cstr(game,0x3985b0)%(b'Restor.',b'6',cstr(game,0x398590)%(b'1',b'2')),b'Restor. Ch. 6  Day 12')
        for a in (0x37ae58,0x37ae68,0x394c50):
            self.assertEqual(cstr(elf,a),cstr(game,a))

    def test_archive_thumbnails(self):
        from build import art
        from tim2 import pictures
        from archive_extras import THUMBS
        original=unpack(entry(1164))
        edited,loc=art(original,{k:r for k,r in translations().items() if k.startswith('T1164.')})
        self.assertEqual(set(loc),{f'T1164.{j:03}' for j in THUMBS})
        restored=bytearray(edited)
        for j,(_,w,h,t,o,n,pal,c) in enumerate(pictures(original)):
            if j not in THUMBS:continue
            self.assertNotEqual(edited[o:o+n],original[o:o+n])
            for y in [*range(2,12),*range(95,105)]:
                p=o+y*w
                restored[p:p+152]=original[p:p+152]
        self.assertEqual(bytes(restored),original)
        packed=repack(1164,edited)
        self.assertLessEqual(len(packed),154*2048)
        self.assertEqual(unpack(packed),edited)

    def test_two_band_captions(self):
        from captions import CUES,compile_pack
        cues=load(CUES)
        rows=translations()
        _,locations=compile_pack(rows,cues)
        credits=[c for c in cues if c['movie']=='SROLL']
        self.assertEqual(len(credits),53)
        for n in range(1,27):
            first,second=(locations[f'VSROLL.{n+i:03}'] for i in (0,100))
            self.assertEqual((first['start'],first['end']),(second['start'],second['end']))
            self.assertTrue(all(l['y']<56 for l in first['lines']))
            self.assertTrue(all(l['y']>=392 for l in second['lines']))
        argument=[c for c in cues if c['movie']=='E11']
        self.assertEqual(len(argument),6)
        for c in argument:
            self.assertLessEqual(30*len(rows[c['id']]['en']),18*(c['end']-c['start']))
            self.assertTrue(any(o['band']!=c['band'] and o['start']<c['end'] and
                                o['end']>c['start'] for o in argument))

    def test_movie_captions(self):
        import captions as cap
        from pss import PATHS,INDEX
        rows=translations()
        cues=load(cap.CUES)
        pack,loc=cap.compile_pack(rows,cues)
        self.assertEqual({k for k in rows if k.startswith('V')},set(loc))
        self.assertEqual(len(pack),cap.SIZE)
        self.assertEqual(pack[:4],b'CAP1')
        self.assertEqual(cap.OFFSET+cap.SIZE,dat+(hdr(1145)[0]+hdr(1145)[2])*2048)
        self.assertGreaterEqual({c['movie'] for c in cues},
                                {m for m in PATHS if m.startswith('J_')})
        for cue in cues:
            if not cue['movie'].startswith('J_'):continue
            text=rows[cue['id']]['en']
            self.assertLessEqual(len(text)*30000,18.5*1001*(cue['end']-cue['start']),cue['id'])
        self.assertEqual(cap.hooks()[0x13f97c],struct.pack('<I',0x34040000+cap.SIZE+0x250))
        self.assertLess(cap.SIZE+0x250,65536)
        for i,m in enumerate(sorted({c['movie'] for c in cues})):
            sector,p=struct.unpack_from('<II',pack,4+i*8)
            self.assertEqual(sector*2048,files[PATHS[m]][0])
            lines=sorted(l['offset'] for c in loc.values() if c['movie']==m for l in c['lines'])
            for offset in lines:
                a,b,x,y,n=struct.unpack_from('<5H',pack,p)
                self.assertEqual(p+12,offset)
                self.assertLess(a,b)
                self.assertLessEqual(b,INDEX[PATHS[m]]['frames'])
                self.assertTrue(y+20<=56 or 392<=y<=428)
                self.assertEqual(n%4,0)
                self.assertIn(0,pack[offset:p+n])
                p+=n
            self.assertEqual(pack[p:p+2],b'\xff\xff')
        with self.assertRaises(ValueError):cap.compile_pack(rows,cues+cues[:1])
        k=cues[0]['id']
        for bad in ('W'*45,'a\nb\nc','bad\x00'):
            with self.assertRaises(ValueError):cap.compile_pack({**rows,k:{**rows[k],'en':bad}},cues)

    def test_combat_banners(self):
        import banners
        self.assertEqual(set(banners.ORDER),set(range(56)))
        self.assertEqual(len(banners.ORDER),57)
        native=struct.unpack_from('<56I',elf,0x36f6e0-DELTA)
        self.assertEqual(set(range(1002,1059))-set(native),{1026})
        self.assertEqual([banners.ORDER[i-1002] for i in native],list(range(56)))
        self.check_planes(banners.artwork(),90)
        labels={(i,j):s for i,j,s in banners.artwork()}
        for i in range(1002,1059):
            src=unpack(entry(i))
            for j,(_,w,h,t,o,n,p,c) in enumerate(banners.pictures(src)):
                if j==1:continue
                self.assertEqual((i,j) in labels,any(src[o:o+n]))
        for i,k in [(1025,1026),(1018,1023),(1019,1024)]:
            self.assertEqual(labels[i,0],labels[k,0])
        self.assertNotEqual(labels[1018,0],labels[1019,0])
        for i in banners.OUTCOMES:
            src=unpack(entry(i))
            _,w,h,t,o,n,*_=next(banners.pictures(src))
            plane=banners.render(i,0,src[o:o+n],w,h,t,labels[i,0])
            for y in range(h):
                row=plane[240*y:240*(y+1)]
                self.assertFalse(any(row[:22]+row[118:122]+row[216:]))
            self.assertTrue(any(plane))
    def test_mode_results(self):
        import mode_results
        from build import art
        from tim2 import pictures
        self.check_planes(mode_results.artwork(),32)
        tr=translations()
        def plane(i,j):
            key=f'T{i}.{j:03}'
            src=unpack(entry(i))
            data,_=art(src,{key:tr[key]})
            _,w,h,t,o,n,p,c=list(pictures(src))[j]
            if key=='T966.001':
                for y in range(h):
                    start=o+y*w//2
                    self.assertEqual(src[start:start+8],data[start:start+8])
            return data[o:o+n+p]
        plane(966,1)
        self.assertEqual(plane(991,34),plane(986,36))
        self.assertEqual(plane(1069,0),plane(1070,0))
        self.assertEqual(plane(991,38),plane(991,41))
    def test_trials(self):
        import trials,boards
        from disc import u
        tr=translations()
        game,loc=exe(tr)
        self.assertEqual(len(list(trials.fields())),10)
        for row,(addr,n,en) in zip(trials.fields(),trials.text(),strict=True):
            key=row['id']
            self.assertEqual((row['sig'],en),(tr[key]['sig'],tr[key]['en']))
            if 'master' in row:
                self.assertEqual(u(game,row['refs'][0]-DELTA),loc[row['master']]['address'])
        self.assertLessEqual(boards.ROTATE+len(boards.hooks()[boards.ROTATE]),trials.RANK)
        for a,b in trials.hooks().items():
            self.assertEqual(game[a-DELTA:a-DELTA+len(b)],b)
        for a,size in ((0x37b008,0x98),(0x33100a,58*176)):
            self.assertEqual(elf[a-DELTA:a-DELTA+size],game[a-DELTA:a-DELTA+size])
        self.check_planes(trials.artwork(),35)
    def test_fighter_styles(self):
        import trials
        from disc import u
        from records import cstr
        game,_=exe(translations())
        for j in range(9):
            self.assertLessEqual(9*len(cstr(game,u(game,0x3342e0-DELTA+4*j))),153)
        for i,count in ((985,12),(987,10)):
            src=unpack(entry(i))
            data=bytearray(src)
            trials.widen_styles(data,i)
            self.assertEqual(len(set(trials.STYLE_ROWS[i])),count)
            for p in trials.STYLE_ROWS[i]:
                self.assertEqual(struct.unpack_from('<4I',data,p+24),(0,18,153,36))
                struct.pack_into('<I',data,p+32,108)
            self.assertEqual(data,src)
    def check_planes(self,artwork,count):
        from build import art
        from tim2 import pictures
        tr=translations()
        groups={}
        for i,j,en in artwork:
            key=f'T{i}.{j:03}'
            self.assertEqual(en,tr[key]['en'])
            groups.setdefault(i,{})[key]=tr[key]
        self.assertEqual(sum(map(len,groups.values())),count)
        for i,group in groups.items():
            src=unpack(entry(i))
            after,_=art(src,group)
            restore=bytearray(after)
            for j,(_,w,h,t,o,n,p,c) in enumerate(pictures(src)):
                if f'T{i}.{j:03}' in group:
                    self.assertNotEqual(src[o:o+n],after[o:o+n])
                    restore[o:o+n]=src[o:o+n]
            if 'T985.002' in group or 'T987.001' in group:
                import trials
                for p in trials.STYLE_ROWS[i]:
                    self.assertEqual(struct.unpack_from('<I',restore,p+32),(153,))
                    struct.pack_into('<I',restore,p+32,108)
            self.assertEqual(src,restore)
    def test_mode_labels(self):
        import mode_labels as ml
        from build import art
        import numpy as np
        tr=translations()
        rows=list(ml.records())
        self.assertEqual(len(rows),51)
        self.assertEqual(len(ml.SHARED),41)
        for row in rows:
            for field in ('sig','en'):self.assertEqual(row[field],tr[row['id']][field])
        planes={}
        targets=ml.UNIQUE.keys()|ml.SHARED.keys()|set(ml.SHARED.values())
        for member in {i for i,j in targets}:
            src=unpack(entry(member))
            group={k:tr[k] for i,j in targets if i==member for k in [f'T{i}.{j:03}']}
            after,_=art(src,group)
            restore=bytearray(after)
            for j,(_,w,h,t,o,n,p,c) in enumerate(ml.pictures(src)):
                if (member,j) not in targets:continue
                planes[member,j]=after[o:o+n+p]
                self.assertNotEqual(src[o:o+n],after[o:o+n])
                restore[o:o+n]=src[o:o+n]
                if (member,j) in ml.BUTTONS:
                    changes=np.bitwise_xor(np.frombuffer(src[o:o+n],'u1'),np.frombuffer(after[o:o+n],'u1'))
                    pixels=np.stack((changes&15,changes>>4),axis=1).reshape(h,w)
                    for x,end in ml.BUTTONS[member,j]:
                        self.assertTrue(pixels[:,x:end].any())
                        pixels[:,x:end]=0
                    self.assertFalse(pixels.any())
            # The Story reference member includes the previously checked
            # recruitment layout. The alternate-mode copies keep native UVs.
            if member==963:
                import boards
                self.assertEqual(boards.layout(src),restore)
            else:self.assertEqual(src,restore)
        for key,master in ml.SHARED.items():self.assertEqual(planes[key],planes[master])
    def test_legends_menus(self):
        import legend_menu as lm
        from build import art
        tr=translations()
        rows=list(lm.records())
        self.assertEqual(len(rows),39)
        self.assertEqual(len({r['id'] for r in rows}),39)
        self.assertEqual(len(set(lm.ORDER)),12)
        game,_=exe(tr)
        for a,b in lm.hooks().items():
            self.assertEqual(game[a-DELTA:a-DELTA+len(b)],b)
        planes={}
        for i in (964,981,993,1145):
            src=unpack(entry(i))
            group={r['id']:tr[r['id']] for r in rows if r['id'].startswith(f'T{i}.')}
            if i==964:group={f'T964.{j:03}':tr[f'T964.{j:03}'] for j in lm.SHARED.values()}
            data,_=art(src,group)
            restore=bytearray(data)
            desc=list(lm.pictures(src))
            for key in group:
                j=int(key[-3:])
                _,w,h,t,o,n,p,c=desc[j]
                self.assertNotEqual(data[o:o+n],src[o:o+n])
                planes[i,j]=data[o:o+n+p]
                restore[o:o+n]=src[o:o+n]
            self.assertEqual(restore,src)
        for j,master in lm.SHARED.items():self.assertEqual(planes[993,j],planes[964,master])
        self.assertEqual(planes[981,40],planes[1145,8])
        for row in rows:
            self.assertEqual(tr[row['id']]['en'],row['en'])
            self.assertEqual(tr[row['id']]['sig'],row['sig'])
    def test_floor_legends(self):
        import floors
        from build import art
        tr=translations()
        for i,boxes in floors.BOXES.items():
            k=f'T{i}.000'
            src=unpack(entry(i))
            result,_=art(src,{k:tr[k]})
            check=bytearray(result)
            self.assertEqual(tr[k]['en'],'1F|2F')
            _,w,h,depth,o,n,*_=next(floors.pictures(src))
            self.assertEqual((w,h,depth),(256,256,5))
            for x,y in boxes:
                diff=0
                for line in range(y,y+18):
                    a=o+w*line+x
                    diff+=sum(b!=c for b,c in zip(src[a:a+32],result[a:a+32]))
                    check[a:a+32]=src[a:a+32]
                self.assertGreater(diff,100,k)
            self.assertEqual(bytes(check),src,k)
    def test_auto_and_locked_skill(self):
        from build import art
        from tim2 import pictures
        tr=translations()
        self.assertIn('reset',tr['T969.056']['en'])
        self.assertNotIn('left',tr['T969.056']['en'])
        for menu in ('Forms','Draw Skills'):
            self.assertIn(menu,tr['T969.061']['en'])
        src=unpack(entry(982))
        key='T982.297'
        output,_=art(src,{key:tr[key]})
        _,w,h,t,o,n,*_=list(pictures(src))[297]
        self.assertEqual((w,h,t),(120,96,4))
        def row(y):
            raw=output[o+y*w//2:o+(y+1)*w//2]
            return bytes(v for b in raw for v in (b&15,b>>4))
        for y in range(23):
            self.assertEqual(row(y)[42:114],bytes(16)+row(y+46)[57:113])
    def test_edit_arts(self):
        import arts
        from records import cstr
        from disc import u
        tr=translations()
        game,loc=exe(tr)
        self.assertEqual(len(list(arts.fields())),598)
        self.assertEqual(len(list(arts.artwork())),59)
        for r in arts.fields():
            s=tr[r['id']]['en']
            arts.validate(r,s)
            self.assertEqual(cstr(game,r['addr']),s.encode())
            self.assertEqual(s.count('\n'),r['jp'].count('\n'))
        for base,n,size,length in [(arts.MOVES,492,24,13),(arts.TEAM,56,176,28)]:
            for i in range(n):
                a=base-DELTA+size*i
                self.assertEqual(game[a+length:a+size],elf[a+length:a+size])
        for start in arts.DIGITS:
            for hit in range(11):
                pair=game[start-DELTA+hit*2:start-DELTA+hit*2+2]
                self.assertEqual(pair+cstr(game,0x393ec0)[2:],f'{hit:2d}x'.encode())
        for i in range(14):
            p=0x366b20+4*i-DELTA
            self.assertEqual(u(game,p),u(elf,p))
            self.assertEqual(len(cstr(game,u(game,p)).splitlines()),6 if i else 5)
        for a,b in arts.hooks().items():self.assertEqual(game[a-DELTA:a-DELTA+len(b)],b)
        tr['E2A5E80']['en']='a'*13
        with self.assertRaises(ValueError):exe(tr)
    def test_summary_ui(self):
        from collections import Counter
        import summary_ui as su
        from disc import u
        from records import cstr
        tr=translations()
        game,loc=exe(tr)
        self.assertEqual(len(list(su.fields())),44)
        self.assertEqual(len(list(su.artwork())),136)
        self.assertEqual(game[0x393958-DELTA:0x3939a0-DELTA],elf[0x393958-DELTA:0x3939a0-DELTA])
        for r in su.fields():
            k=r['id']
            val=cstr(game,loc[k]['address']).decode()
            self.assertEqual(val,tr[k]['en'])
            if r['group']=='name_display':
                self.assertLessEqual(len(val)*11,96)
                self.assertEqual(cstr(game,loc[k]['address']-8),r['jp'].encode('cp932'))
        self.assertLessEqual(pixels(tr['E393310']['en']%(999,59)),148)
        groups=unpack(entry(1439))
        self.assertEqual(u(groups),48)
        cells=[groups[u(groups,4+4*i):].split(b'\0',1)[0].decode('cp932') for i in range(48)]
        self.assertEqual([len(x) for x in cells[-2:]],[62,25])
        self.assertEqual(cells[46][10:14],'ＡＢＣＤ')
        self.assertEqual(len(set(su.KANA)-{'_'}),46)
        data=unpack(entry(973))
        desc=list(su.pictures(data))
        for i,j,jp,s in su.artwork():
            key=f'T{i}.{j:03}'
            self.assertEqual(tr[key]['en'],s)
            if i!=973:continue
            _,w,h,t,o,n,*_=desc[j]
            raw=su.compile_label(data[o:o+n],w,h,t,key,s)
            fg=Counter(c for b in raw for c in (b&15,b>>4) if c).most_common(1)[0][0]
            self.assertGreater(data[o+n+4*fg+3],100,key)
    def test_ui_copies(self):
        import summary_ui as su
        from build import art
        tr=translations()
        self.assertEqual(len(su.COPIES),51)
        members={}
        def read(i,j):
            if i not in members:
                d=unpack(entry(i))
                rows={k:r for k,r in tr.items() if k.startswith(f'T{i}.')}
                members[i]=d,art(d,rows)[0],list(su.pictures(d))
            d,translated,desc=members[i]
            _,w,h,t,o,n,p,c=desc[j]
            return (w,h,t,c,d[o:o+n+p],translated[o:o+n+p])
        for copy,master in su.COPIES.items():
            self.assertEqual(read(*master),read(*copy),copy)
            self.assertNotEqual(read(*copy)[4],read(*copy)[5],copy)
    def test_mission_boards(self):
        import boards,estate
        from records import cstr
        from disc import u
        tr=translations()
        game,loc=exe(tr)
        self.assertEqual(len(list(boards.fields())),173)
        refs=set()
        for r in boards.fields():
            k=r['id']
            pos=loc[k]['address']
            self.assertEqual(cstr(game,pos),tr[k]['en'].encode())
            for p in r['refs']:
                refs.add(p)
                self.assertEqual(u(game,p-DELTA),pos)
            if r['group']=='board':
                self.assertTrue(boards.FIRST<=pos<boards.END)
                self.assertLessEqual(boards.extent(tr[k]['en']),160)
        self.assertEqual(len(refs),278)
        for p in range(0x3232b0,0x330a91,176):
            if p not in refs:self.assertEqual(u(game,p-DELTA),boards.EMPTY)
        self.assertEqual(cstr(game,boards.EMPTY),b'')
        with self.assertRaises(ValueError):boards.check(next(boards.titles()),'A'*15)
        data=unpack(entry(963))
        changed=boards.layout(data)
        self.assertEqual(len(data),len(changed))
        for j in range(26):
            style=elf[0x2b8b20-DELTA+j]
            stance=elf[0x2b8b00-DELTA+j]
            for base,index,limit in ((0x334310,style,110),(0x3344c0,stance,66)):
                label=cstr(game,u(game,base-DELTA+index*4))
                self.assertLessEqual(len(label)*11,limit)
        for i in range(9):
            label=cstr(game,u(game,0x3342e0-DELTA+i*4))
            self.assertLessEqual(boards.extent(label.decode()),192)
        aliases=estate.lookup(tr)
        alias={aliases[i]:aliases[i+1:i+16].split(b'\\0')[0].decode() for i in range(0,len(aliases)-16,16)}
        for n in range(1,177):
            name=alias.get(n,tr[f'E{0x330fd0+58*n:06X}']['en'])
            self.assertLessEqual(len(name)*11,192)
        self.assertEqual(tr['T963.070']['en'],tr['T981.075']['en'])
    def test_solo_saved_names(self):
        import estate,speakers,trials
        from vwf import asm
        code=estate.hooks(translations())
        for pc,addr in ((0x272c0c,estate.SOLO_SLOT),(0x26a264,estate.SOLO_TEAM)):
            self.assertEqual(code[pc],asm(pc,f'jal {addr}'))
            self.assertEqual(code[addr][8:12],asm(addr+8,f'jal {speakers.PARTS}'))
            self.assertLessEqual(addr+len(code[addr]),trials.RANK_NAME)
        self.assertEqual(code[estate.SOLO_SLOT][4:8],asm(estate.SOLO_SLOT+4,'move $t2,$t0'))
        self.assertEqual(code[estate.SOLO_TEAM][4:8],asm(estate.SOLO_TEAM+4,'move $t2,$a3'))

    def test_day_intertitle(self):
        from build import art
        from tim2 import pictures
        raw=unpack(entry(988))
        key='T988.000'
        after,_=art(raw,{key:translations()[key]})
        self.assertEqual(len(raw),len(after))
        _,w,h,_,o,n,*_=next(pictures(raw))
        self.assertEqual((w,h,n),(400,64,12800))
        self.assertEqual(raw[o+n:],after[o+n:])
        for y in range(h):
            a=o+y*200
            self.assertEqual(raw[a:a+150],after[a:a+150])
        self.assertNotEqual(raw[o:o+n],after[o:o+n])
        x=[struct.unpack_from('<f',after,p)[0] for p in (0x400,0x528,0x650)]
        self.assertLess(x[0]+89,x[1])
        self.assertEqual(x[1]+30,x[2])

    def test_fighter_slot_date(self):
        tr=translations()
        label=lambda a:tr[f'E{a:06X}']['en']
        for side,name in enumerate(('Restoration','Shogunate')):
            self.assertEqual(label(0x397a38+8*side),name)
            for chapter in range(6):
                line=label(0x395220+8*side)+' '+label(0x395230+8*chapter)+label(0x395310)+'99'
                self.assertLessEqual(len(line),20)
                self.assertTrue(line.endswith(f'Ch. {chapter+1} Day 99'))

    def test_estate(self):
        import estate
        from records import cstr
        from disc import u
        tr=translations()
        game,loc=exe(tr)
        estate.validate(tr)
        self.assertEqual(len(list(estate.fields())),63)
        for r in estate.fields():
            key=r['id']
            self.assertEqual(cstr(game,loc[key]['address']),tr[key]['en'].encode())
            for p in r['refs']:self.assertEqual(u(game,p-DELTA),loc[key]['address'])
        # Preserving the original roster lets old card data keep both names.
        self.assertEqual(game[0x330fd0-DELTA:0x3337ea-DELTA],elf[0x330fd0-DELTA:0x3337ea-DELTA])
        short=estate.lookup(tr)
        aliases={short[i]:short[i+1:i+16].split(b'\0')[0].decode() for i in range(0,len(short)-16,16)}
        self.assertEqual(aliases[37],'Mochizuki K.')  # vertical 18-letter roster entry
        for n in range(1,177):
            full=tr[f'E{0x330fd0+58*n:06X}']['en']
            self.assertLessEqual(pixels(aliases.get(n,full)),140)
            self.assertEqual(n in aliases,pixels(full)>140 or len(full)*11>192)
        for a,b in estate.hooks(tr).items():self.assertEqual(game[a-DELTA:a-DELTA+len(b)],b)
        for key,txt in [('E397A18','Easy'),('E393730','Day %d'),('E397A38','Restoration route')]:
            bad={**tr,key:{**tr[key],'en':txt}}
            with self.assertRaises(ValueError):estate.validate(bad)
    def test_speakers(self):
        import speakers as sp
        from records import cstr
        from disc import u
        tr=translations()
        game,loc=exe(tr)
        sp.verify(game,tr)
        fields=list(sp.fields())
        self.assertEqual(len(fields),256)
        self.assertEqual(len({r['id'] for r in fields}),256)
        glossary={r['jp'].replace(' ',''):r['en'] for r in load(sp.GLOSSARY)['names']}
        glossary.update(load(sp.GLOSSARY)['speaker_roles'])
        for r in fields:
            meta=loc[r['id']]
            self.assertEqual(cstr(game,r['addr']),cstr(elf,r['addr']))
            self.assertTrue(sp.DATA<=meta['address']<sp.END)
            if r['group']=='speaker':
                full,hud,ally=meta['variants']
                self.assertEqual(full,glossary[r['jp'].replace(' ','')])
                self.assertLessEqual(pixels(ally),76)
                self.assertLessEqual(pixels(hud),98)
                self.assertLess(len(full),32)
        intervals=[]
        import estate
        import boards
        import summary_ui
        for a,body in list(hooks().items())+list(sp.hooks().items())+list(estate.hooks(tr).items())+list(boards.hooks().items())+list(summary_ui.hooks().items()):
            self.assertEqual(game[a-DELTA:a-DELTA+len(body)],body)
            intervals.append((a,a+len(body)))
        intervals.sort()
        for (_,end),(start,_) in zip(intervals,intervals[1:]):self.assertLessEqual(end,start)
        count=0
        for r in messages(elf):
            if r['status']!='numeric test line':continue
            val=cstr(game,u(game,r['ptr']-DELTA))
            self.assertEqual(val.removeprefix(b'No.'),str(r['number']).encode())
            count+=val.startswith(b'No.')
        self.assertEqual(count,1869)
        tr['E33100A']['en']='W'*32
        with self.assertRaises(ValueError):sp.compile_labels(tr)
    def test_field_messages(self):
        import field_text as field
        from records import cstr,TOKEN
        from disc import u
        tr=translations()
        game,loc=exe(tr)
        rows=field.source_rows()
        active=[r for r in rows if r['status']=='pending']
        self.assertEqual(len(active),1260)
        self.assertEqual(sum(r['number']<240 for r in active),214)
        self.assertEqual(sum(501<=r['number']<=573 for r in active),73)
        self.assertEqual({r['id'] for r in messages(elf) if r['status']=='pending'},
                         {k for k in tr if k.startswith('M')})
        self.assertEqual(len(game),len(elf))
        self.assertEqual(len(list(messages(game))),3373)
        self.assertEqual(game[0x343b34-DELTA:0x343de0-DELTA],elf[0x343b34-DELTA:0x343de0-DELTA])
        field.verify(game,tr)
        for r in active:
            k=r['id']
            a=u(game,r['ptr']-DELTA)
            self.assertEqual(a,loc[k]['address'])
            self.assertEqual(loc[k]['number'],r['number'])
            self.assertEqual(cstr(game,a),tr[k]['en'].encode('ascii'))
            self.assertEqual(TOKEN.findall(tr[k]['en']),r['tokens'])
            lines=tr[k]['en'].splitlines()
            self.assertTrue(1<=len(lines)<=2 and all(field.fits(s) for s in lines))
        table={r['id']:tr[r['id']] for r in active}
        base=bytearray(elf)
        field.training.insert(base,{k:t for k,t in tr.items() if k.startswith('M') and int(k[1:],16)>=field.FIRST})
        self.assertEqual(set(field.insert(bytearray(base),table)),set(table))
        for invalid in ['W'*44,'a'*49,'a\nb\nc','trailing ','%s','a\x00b']:
            bad=dict(table)
            bad['M33EA10']={**bad['M33EA10'],'en':invalid}
            with self.assertRaises(ValueError):field.insert(bytearray(base),bad)
        del table['M33EA10']
        with self.assertRaises(ValueError):field.insert(bytearray(base),table)
    def test_message_ranges(self):
        from inspect_game import message_ranges
        groups=list(message_ranges(elf))
        self.assertEqual(len(groups),41)
        self.assertEqual(sum(b-a+1 for a,b,_ in groups),5173)
        rows=list(messages(elf))
        self.assertEqual(len(rows),3373)
        self.assertEqual(sum(r['status']=='numeric test line' for r in rows),1920)
        numbers={r['id']:r['number'] for r in rows}
        self.assertEqual(len(set(numbers.values())),len(rows))
        self.assertEqual(numbers['M33EA10'],0)
        self.assertEqual(numbers['M33EDD0'],1200)
        self.assertEqual(numbers['M343830'],10000)
        self.assertEqual(numbers['M343B30'],10192)
    def test_profiles(self):
        from profiles import check,fields,meta,wrap
        from records import cstr
        tr=translations()
        group={k:r for k,r in tr.items() if k.startswith('D1434.')}
        rows=list(split(1434,unpack(entry(1434))))
        self.assertEqual((len(rows),len(group)),(912,356))
        check(group,rows)
        data=join(1434,rows,group)
        self.assertLessEqual(len(data),65536)
        self.assertLessEqual(len(repack(1434,data)),32768)
        for a,b in zip(rows,split(1434,data),strict=True):
            self.assertEqual(b['jp'],group.get(a['id'],{}).get('en',a['jp']))
        with self.assertRaises(ValueError):wrap('X'*57,False)
        game,_=exe(tr)
        self.assertEqual(len(list(fields())),335)
        self.assertEqual(cstr(game,0x3696c0),b'Mibu Roshigumi')
        for i in range(114):
            a,n,*_=meta(i)
            self.assertEqual(cstr(game,a+4),cstr(elf,a+4))
            if n in (1,2):self.assertEqual(cstr(game,a+14),b'')
        for r in fields():
            self.assertEqual(cstr(game,r['addr']),tr[r['id']]['en'].encode())
            if r['group']=='profile_short':
                self.assertLessEqual(len(tr[r['id']]['en']),12)
                for addr,code in hooks().items():
                    self.assertTrue(addr+len(code)<=r['addr'] or addr>=r['addr']+r['slot'])
        chunks=sorted(hooks().items())
        for (a,code),(b,_) in zip(chunks,chunks[1:]):self.assertLessEqual(a+len(code),b)
    def test_recruitment(self):
        from recruitment import check,validate,speakers
        group={k:r for k,r in translations().items() if k.startswith('D1437.')}
        rows=list(split(1437,unpack(entry(1437))))
        self.assertEqual(speakers()[28],37)
        check(group,rows)
        data=join(1437,rows,group)
        self.assertLessEqual(len(data),0x2800)
        self.assertLessEqual(len(repack(1437,data)),6144)
        for r in split(1437,data):
            self.assertEqual(r['jp'],group[r['id']]['en'])
        for text in ('A'*33+'\nB','a\nb\nc','\n','a\n%','a\nb '):
            with self.assertRaises(ValueError):validate(text)
    def test_training(self):
        from training import check,validate,validate_label,lesson_rows,START,LIMIT,FIRST,END,insert
        from records import training_ui,cstr,TOKEN
        from disc import u
        tr=translations()
        raw=unpack(entry(1435))
        rows=list(split(1435,raw))
        group={k:r for k,r in tr.items() if k.startswith('D1435.')}
        self.assertEqual(len(group),45)
        check(group,rows)
        data=join(1435,rows,group)
        self.assertLessEqual(len(data),0x2800)
        self.assertLessEqual(len(repack(1435,data)),4096)
        rebuilt=list(split(1435,data))
        for a,b in zip(rows,rebuilt,strict=True):
            self.assertEqual(a['tokens'],b['tokens'])
            self.assertEqual(bool(a['jp']),bool(b['jp']))
        with self.assertRaises(ValueError):validate('long'*7+'\n'*11)
        with self.assertRaises(ValueError):validate('no'+'\n'*12)
        with self.assertRaises(ValueError):validate('%%c2bad\n'+'\n'*10)
        ui=list(training_ui())
        self.assertEqual(len(ui),48)
        with self.assertRaises(ValueError):validate_label(ui[18],'Draw your sword')
        game,_=exe(tr)
        for r in ui:
            if r['group']=='topic':
                p=r['addr']-DELTA
                self.assertEqual(game[p+12:p+48],elf[p+12:p+48])
            for a in [u(game,p-DELTA) for p in r['refs']] or [r['addr']]:
                self.assertEqual(cstr(game,a),tr[r['id']]['en'].encode())
        lessons=list(lesson_rows())
        self.assertEqual(len(lessons),193)
        for r in lessons:
            a=u(game,r['ptr']-DELTA)
            self.assertTrue(START<=a<LIMIT and a%4==0)
            text=cstr(game,a).decode('ascii')
            self.assertEqual(tr[r['id']]['en'],text)
            self.assertEqual(TOKEN.findall(text),r['tokens'])
        # Confirm that all other references into this pool are accounted for.
        import field_text
        field_text.verify(game,tr)
        self.assertFalse(any(r['address']>=START and not FIRST<=r['ptr']<END for r in messages(elf)))
        bad={r['id']:tr[r['id']] for r in lessons}
        bad['M343838']={**bad['M343838'],'en':'R1'}
        with self.assertRaises(ValueError):insert(bytearray(elf),bad)
    def test_equipment(self):
        from equipment import validate_label,validate,check,CAPACITY
        from records import equipment_ui,cstr
        tr=translations()
        group={k:r for k,r in tr.items() if k.startswith('D1432.')}
        rows=list(split(1432,unpack(entry(1432))))
        check(group,rows)
        self.assertEqual(len(group),70)
        data=join(1432,rows,group)
        self.assertLessEqual(len(data),CAPACITY)
        self.assertLessEqual(len(repack(1432,data)),8192)
        self.assertEqual(list(split(1432,data))[-1]['jp'],'')
        with self.assertRaises(ValueError):validate('text\n'*12)
        with self.assertRaises(ValueError):validate('W'*33+'\n')
        labels=list(equipment_ui())
        self.assertEqual(len(labels),197)
        with self.assertRaises(ValueError):validate_label(labels[0],'W'*16)
        game,_=exe(tr)
        for r in labels:
            s=tr[r['id']]['en']
            validate_label(r,s)
            self.assertEqual(cstr(game,r['addr']).decode('ascii'),s)
        for i in range(70):
            p=0x2b6810+70*i+20-DELTA
            self.assertEqual(game[p:p+16],elf[p:p+16])
        p=0x2b6810+70*70-DELTA
        self.assertEqual(game[p:p+20],b'Kondo Wounded'.ljust(20,b'\0'))
        self.assertEqual(game[p+20:p+70],elf[p+20:p+70])
    def test_history(self):
        from history import check,branches,validate,validate_label
        from records import archive_ui,cstr
        tr=translations()
        group={k:v for k,v in tr.items() if k.startswith('D1433.')}
        self.assertEqual(len(group),73)
        raw=unpack(entry(1433))
        rows=list(split(1433,raw))
        check(group,rows)
        data=join(1433,rows,group)
        self.assertLessEqual(len(data),len(raw))
        self.assertEqual(sum(not r['jp'] for r in split(1433,data)),44)
        with self.assertRaises(ValueError):validate('Line\n'*7,False,2)
        with self.assertRaises(ValueError):validate('Line\n'*7,True,0)
        with self.assertRaises(ValueError):validate('W'*50+'\n',False,0)
        self.assertEqual(len(list(archive_ui())),121)
        game,_=exe(tr)
        for i in range(39):
            pos=0x36ac60+172*i-DELTA
            for off,n in [(0,4),(68,4),(136,36)]:
                self.assertEqual(game[pos+off:pos+off+n],elf[pos+off:pos+off+n])
            self.assertTrue(all(0<=x<=7 for x in branches(i)))
        for row in archive_ui():
            value=tr[row['id']]['en']
            validate_label(row,value)
            self.assertEqual(cstr(game,row['addr']).decode('ascii'),value)
            if row['group']=='link':
                for j in range(7):
                    chapter=tr[f'E{0x36a8a0+j*64:06X}']['en']
                    self.assertLess(len(value%chapter)+1,32)
    def test_headquarters(self):
        from build import art
        from labels import PROMPTS
        from tim2 import pictures
        import numpy as np
        rows=translations()
        self.assertEqual(rows['T976.010']['en'],'System')
        self.assertEqual(rows['T1061.010']['en'],'Exit')
        for i in (964,976,980,982,983,1061):
            before=unpack(entry(i))
            subset={k:r for k,r in rows.items() if k.startswith(f'T{i}.')}
            after,_=art(before,subset)
            self.assertEqual(len(after),len(before))
            cursor=0
            for j,(_,w,h,t,o,n,*_) in enumerate(pictures(before)):
                if i==983 and j in (18,19,31,32,36,37,38):
                    self.assertEqual(before[cursor:o+n],after[cursor:o+n])
                    self.assertNotEqual(before[o+n:o+n+64],after[o+n:o+n+64])
                    cursor=o+n+64
                    continue
                if f'T{i}.{j:03}' not in subset:continue
                self.assertEqual(before[cursor:o],after[cursor:o])
                self.assertNotEqual(before[o:o+n],after[o:o+n])
                cursor=o+n
                if i!=964 or j not in PROMPTS:continue
                def plane(data):
                    packed=np.frombuffer(data[o:o+n],dtype='u1')
                    return np.stack((packed&15,packed>>4),axis=1).reshape(h,w)
                keep=np.ones((h,w),dtype=bool)
                for x,end in PROMPTS[j]:keep[:,x:end]=False
                self.assertTrue(np.array_equal(plane(before)[keep],plane(after)[keep]),j)
            self.assertEqual(before[cursor:],after[cursor:])
    def test_stream(self):
        import hashlib,io,build
        from unittest.mock import patch
        original=b'original disc data'
        output=io.BytesIO()
        with patch.object(build,'ISO') as source,patch.object(build,'SHA',hashlib.sha256(original).hexdigest()):
            source.stat.return_value.st_size=len(original)
            source.open.return_value=io.BytesIO(original)
            expected=build.stream({0:b'edited  ',14:b'bits'},output,check_source=True)
            self.assertEqual(output.getvalue(),b'edited   disc bits')
            self.assertEqual(expected,hashlib.sha256(output.getvalue()).hexdigest())
            source.open.return_value=io.BytesIO(b'X'+original[1:])
            with self.assertRaisesRegex(ValueError,'Unexpected source'):
                build.stream({0:b'edited  '},check_source=True)
    def test_dialogue_fidelity(self):
        self.assertEqual(wrap('Hello.|Goodbye.'), ['Hello.', 'Goodbye.'])
        sample='We have to get out of here before the rest of the Shinsengumi arrive.'
        self.assertEqual(' '.join(wrap(sample)),sample)
        self.assertEqual(len(wrap(sample)),2)
        approved=translations()
        for index,group in GROUPS.items():
            if group!='dialogue':continue
            rows=list(split(index,unpack(entry(index))))
            for row in rows:
                if not row or row['status']=='empty':continue
                key=row['id']
                self.assertIn(key,approved)
                target=approved[key]
                self.assertEqual(target['sig'],row['sig'])
                self.assertEqual(target['en'][:5],row['tokens'][0])
                lines=target['en'][5:].split('\n')
                self.assertLessEqual(len(lines),2)
                for line in lines:
                    self.assertTrue(line and line.strip()==line and line.isprintable(),key)
                    self.assertLessEqual(dialogue_width(line),480,key)
    def test_title_cards(self):
        from title_cards import titles
        from tim2 import pictures
        from build import art
        changes=translations()
        cards=list(titles())
        self.assertEqual(len(cards),115)
        for i,j,en in cards:
            key=f'T{i}.{j:03}'
            self.assertEqual(changes[key]['en'],en)
            if i not in (992,1417,1482,1483,1565):continue
            source=unpack(entry(i))
            p,w,h,t,o,n,pal,c=list(pictures(source))[j]
            data,_=art(source,{key:changes[key]})
            self.assertEqual(source[:o],data[:o])
            self.assertEqual(source[o+n:],data[o+n:])
            self.assertNotEqual(source[o:o+n],data[o:o+n])
    def test_legends_scrolls(self):
        from narration import validate,layout
        import re
        raw=unpack(entry(1438))
        source=list(split(1438,raw))
        edits={k:v for k,v in translations().items() if k.startswith('D1438.')}
        self.assertEqual(len(source),102)
        self.assertEqual(len(edits),95)
        rebuilt=join(1438,source,edits)
        self.assertLessEqual(len(rebuilt),len(raw))
        for i,(s,t) in enumerate(zip(source,split(1438,rebuilt),strict=True)):
            if not s['jp']:
                self.assertTrue(i%2)
                self.assertEqual(t['jp'],'')
                self.assertNotIn(s['id'],edits)
                continue
            validate(t['jp'])
            self.assertEqual(edits[s['id']]['en'],t['jp'])
            continued=i%2==0 and bool(source[i+1]['jp'])
            self.assertEqual(layout(' '.join(t['jp'].splitlines()),continued),t['jp'])
            if continued:self.assertEqual(t['jp'].count('\n'),16)
        call=struct.pack('<I',0x0c000000|(0x275df0>>2))
        self.assertEqual([m.start()+DELTA for m in re.finditer(re.escape(call),elf)],
                         [0x275fa4,0x276010])
        for pc,old,new in [(0x275dfc,0x24020015,0x24020029),(0x275e38,0x24c60002,0x24c60001)]:
            self.assertEqual(struct.unpack_from('<I',elf,pc-DELTA)[0],old)
            self.assertEqual(struct.unpack('<I',hooks()[pc])[0],new)
        for text in ['A'*41+'\n','A\n'*17,'%c1\n','A','\n','\u3042\n','x\r\n','a\n\nb\n']:
            with self.assertRaises(ValueError):validate(text)
        edits.pop('D1438.001')
        with self.assertRaisesRegex(ValueError,'Incomplete Legends'):plan(edits)
    def test_mission_pages(self):
        from missions import validate
        from vwf import MISSION
        rows=list(split(1436,unpack(entry(1436))))
        edits={k:t for k,t in translations().items() if k.startswith('D1436.')}
        self.assertEqual(len(rows),628)
        self.assertEqual(len(edits),313)
        self.assertEqual(sum(r['status']=='empty' for r in rows),315)
        rebuilt=list(split(1436,join(1436,rows,edits)))
        for a,b in zip(rows,rebuilt,strict=True):
            if a['status']=='empty':
                self.assertEqual(a['sig'],b['sig'])
                self.assertNotIn(a['id'],edits)
            else:
                self.assertEqual(b['jp'],edits[a['id']]['en'])
                validate(b['jp'])
        for s in ['X'*20+'\n','One\n'*10,'X','\u3042\n','%s\n','\n','a\n\nb\n']:
            with self.assertRaises(ValueError):validate(s)
        for pc in (0x1d451c,0x240bec):
            self.assertEqual(struct.unpack_from('<I',elf,pc-DELTA)[0],0x0c000000|(0x1e26b0>>2))
            self.assertEqual(struct.unpack('<I',hooks()[pc])[0],0x0c000000|(MISSION>>2))
    def test_legend_titles(self):
        edits=translations()
        group=[r for r in ui() if r['group']=='legend' and r['refs']]
        self.assertEqual(len(group),42)
        self.assertEqual(sum(len(r['refs']) for r in group),51)
        self.assertCountEqual([edits[r['id']]['en'] for r in group],
                              [edits[f'T1148.{j:03}']['en'] for j in range(42)])
        for a,b in [('T981.020','E394D50'),('T981.021','T1147.000'),('T981.005','T1159.000'),
                    ('T963.063','T981.068'),('T963.073','T981.078')]:
            self.assertEqual(edits[a]['en'],edits[b]['en'])
    @unittest.skipUnless((ROOT/'work/ui/font55-story.png').is_file(), 'Local PCSX2 capture archive required')
    def test_screenshot_index(self):
        from PIL import Image
        known=translations()
        index=load(ROOT/'work/ui/index.json')
        width,height=index['image']
        for name,regions in index.get('dynamic_regions',{}).items():
            with Image.open(ROOT/'work/ui'/name) as img:self.assertEqual(img.size,(width,height))
            for label,x,y,w,h in regions:
                self.assertTrue(label and 0<=x<x+w<=width and 0<=y<y+h<=height)
        for name in index['untranslated']:
            with Image.open(ROOT/'work/ui'/name) as img:
                self.assertEqual(img.size,(width,height))
        for name,regions in index['regions'].items():
            with Image.open(ROOT/'work/ui'/name) as img:
                self.assertEqual(img.size,(width,height))
            for key,x,y,w,h in regions:
                self.assertTrue(key in known,(name,key))
                self.assertTrue(0<=x<x+w<=width and 0<=y<y+h<=height)
    def test_lossless(self):
        for i in GROUPS:
            raw=unpack(entry(i))
            self.assertEqual(join(i,list(split(i,raw)),{}),raw)
            self.assertEqual(repack(i,raw),entry(i))
        self.assertEqual(relocate(elf,{}),elf)
    def test_ucl(self):
        for i in [962,969,979,1062,1318]:
            raw=unpack(entry(i))[:16384]
            comp=encode(raw,7)
            block=entry(i)[:18]+struct.pack('>II',len(raw),len(comp))+comp+bytes(4)
            self.assertEqual(unpack(block),raw)
    def test_metadata(self):
        rows=translations()
        r=next(r for r in ui() if r['id']=='E396080')
        self.assertEqual(r['refs'],[0x3705dc])
        self.assertEqual(len(cardrefs()),105)
        names=load(ROOT/'work/glossary/terms.json')['names']
        for person in names:
            count=sum(person['en'] in rows[f'E{a:06X}']['en'] for a in cardrefs())
            if person.get('id') in [3,4,5,6,7,8,9,10,11,12,13,15]:self.assertEqual(count,5)
    def test_bounds(self):
        self.assertGreater(pixels('W'),pixels('i'))
        for addr,code in hooks().items():
            self.assertEqual(addr%4,0)
            self.assertTrue(0x100000<=addr and addr+len(code)<=0x39da00)
            if addr>=BASE:self.assertLessEqual(addr+len(code),0x397730)
        self.assertEqual(len(exe(translations())[0]),len(elf))
        for key,r in translations().items():
            if key.startswith('D13'):
                self.assertLessEqual(max(map(dialogue_width,r['en'][5:].split('\n'))),480)
    def test_invalid(self):
        raw=unpack(entry(1319))
        rows=list(split(1319,raw))
        row=rows[0]
        for edit in [{'sig':'bad','en':'%p065Bad'},{'sig':row['sig'],'en':'missing token'},
                     {'sig':row['sig'],'en':'%p064wrong speaker'},{'sig':row['sig'],'en':'%p065null\0byte'}]:
            with self.assertRaises(ValueError):join(1319,rows,{row['id']:edit})
        with self.assertRaises(ValueError):list(split(1319,raw[:4]+bytes.fromhex('ffffffff')+raw[8:]))
        changes=translations()
        changes['E396080']['en']='W'*100
        with self.assertRaises(ValueError):exe(changes)
    def test_disc_extents(self):
        rows=translations()
        edits,locations=plan(rows)
        self.assertEqual(set(rows),set(locations))
        end=0
        for pos,body in sorted(edits.items()):
            self.assertGreaterEqual(pos,end)
            end=pos+len(body)
            self.assertLessEqual(end,dat+files['BUILD.DAT'][1])
if __name__=='__main__':unittest.main()
