"""Decode a contact sheet by archive ID, with distinct TIM2 picture numbers."""
from tim2 import pictures,preview,source,Image
from PIL import ImageDraw
import sys
for arg in sys.argv[1:]:
    if not arg.isdecimal(): continue
    d=(source/f'{int(arg):04}.bin').read_bytes()
    x=y=line=0
    jobs=[]
    for i,t in enumerate(pictures(d)):
        pic=preview(d,t)
        if not pic or pic.width>512 or pic.height>160: continue
        if x+pic.width+10>1000:
            x=0
            y+=line+22
            line=0
        jobs.append((x,y,i,pic))
        x+=pic.width+10
        line=max(line,pic.height)
    print(arg,len(jobs),[(i,pic.size) for x,y,i,pic in jobs[:3]])
    if '--write' not in sys.argv:continue
    sheet=Image.new('L',(1000,y+line+22),35)
    pen=ImageDraw.Draw(sheet)
    for x,y,i,pic in jobs:
        pen.text((x,y),str(i),255)
        sheet.paste(pic,(x,y+16))
    sheet.save(source/f'sheet{arg}.png')
