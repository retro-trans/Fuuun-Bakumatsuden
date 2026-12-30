"""Project-local Noto Sans faces and PS2 half-width glyph planes."""
from functools import lru_cache
from pathlib import Path
from hashlib import sha256
import struct
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FILE=Path(__file__).with_name('fonts')/'NotoSans.ttf'
DIGEST='bfb7bb691513f12e734dc346c03a03f784912432d7e3fa8e56efcf906fe86b3d'
# Weight and width axes. Only sizes change when fitting fixed rectangles.
STYLES={'heading':(720,95),'compact':(680,83),'emphasis':(800,92),
        'body':(540,94),'caption':(660,89),'target':(675,80),
        'menu':(620,78),'dialogue':(550,82)}

@lru_cache(None)
def check_file():
    if sha256(FILE.read_bytes()).hexdigest()!=DIGEST:
        raise ValueError('Unexpected Noto Sans file')

@lru_cache(maxsize=192)
def face(role,size):
    check_file()
    f=ImageFont.truetype(str(FILE),size)
    f.set_variation_by_axes(list(STYLES[role]))
    return f

# Member, square cell size, bits per pixel, bytes per scanline, baseline.
CELLS={1166:(18,3,7,14),1167:(22,2,6,17)}

@lru_cache(None)
def advance(member,ch):
    """Hinted Noto advance, bounded by the native half-width slots."""
    small=member==1166
    if not 32<=ord(ch)<=126:
        return CELLS[member][0]//2
    font=face('menu',16) if small else face('dialogue',19)
    # Leave word gaps visible after quantization. The 18px renderer has
    # room for the legacy ten-pixel wide letters, the 22px one for eleven.
    return max(4 if small else 5,min(10 if small else 11,round(font.getlength(ch))))

def glyph(member,ch):
    size,bits,pitch,base=CELLS[member]
    small=member==1166
    step=advance(member,ch)
    # Keep the right edge free in both the fixed and proportional renderers.
    limit=min(size//2,step-1)
    f=face('menu' if small else 'dialogue',16 if small else 19)
    canvas=Image.new('L',(40,32))
    ImageDraw.Draw(canvas).text((6,21),ch,anchor='ls',font=f,fill=255)
    x,y,r,b=canvas.getbbox()
    ink=canvas.crop((x,y,r,b))
    if ink.width>limit:
        ink=ink.resize((limit,ink.height),Image.Resampling.LANCZOS)
    left=max(0,(min(size//2,step)-ink.width)//2)
    top=max(0,min(base+y-21,size-ink.height))
    cell=Image.new('L',(size,size))
    cell.paste(ink,(left,top))
    a=np.asarray(cell,dtype=np.int32)
    if small:
        # The lower three levels give a dark edge on textured backgrounds.
        edge=np.asarray(cell.filter(ImageFilter.MaxFilter(3)),dtype=np.int32)
        samples=np.where(a>=40,5+(a>=110).astype(int)+(a>=195).astype(int),(edge*3+127)//255)
        samples[:,min(size//2,step):]=0
    else:
        samples=(a*3+127)//255
    yy,xx=np.where(samples>0)
    box=bytes([int(xx.min()),int(yy.min()),int(xx.max())+1,int(yy.max())+1])
    return pack_rows(samples,bits,pitch),box

def pack_rows(samples,bits,pitch):
    if bits==3:
        samples=samples.copy()
        size=samples.shape[1]
        # The PS2 unpacker at 0x16dfa0 reads the high bits first when
        # a sample straddles two bytes. Each 8-pixel group spans 3 bytes.
        for x in range(2,size,8):
            v=samples[:,x]
            samples[:,x]=(v>>1)|((v&1)<<2)
        for x in range(5,size,8):
            v=samples[:,x]
            samples[:,x]=((v&3)<<1)|(v>>2)
    return b''.join(sum(int(v)<<(bits*x) for x,v in enumerate(row)).to_bytes(pitch,'little')
                    for row in samples)

def render(member,source):
    size,bits,pitch,_=CELLS[member]
    first,metrics=struct.unpack_from('<II',source,4)
    _,offset,length,fmt,s,p,stride,count=struct.unpack_from('<III4HI',source,first)
    if (offset,s,p,stride,length,count)!=(24,size,pitch,size*pitch,4096*size*pitch,4096):
        raise ValueError(('Unexpected font layout',member))
    data=bytearray(source)
    for code in range(33,127):
        index=code-32
        cell,box=glyph(member,chr(code))
        start=first+offset+index*stride
        data[start:start+stride]=cell
        pos=metrics+index*6
        data[pos:pos+4]=box
    return bytes(data)
