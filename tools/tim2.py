"""Index TIM2 subpictures and inspect the 4-bit planes as palette indices."""
import re,struct,sys
from pathlib import Path
from PIL import Image
from disc import source,u
def pictures(d):
 for m in re.finditer(b'TIM2',d):
  start=m.start()
  align=128 if d[start+5] else 16
  p=start+align
  for i in range(int.from_bytes(d[start+6:start+8],'little')):
   if p+48>len(d):break
   size,pal,n,h,colors,fmt,levels,clut,depth,w,height=struct.unpack_from('<IIIHHBBBBHH',d,p)
   if not size or not w or p+size>len(d):break
   yield p,w,height,depth,p+h,n,pal,clut
   p+=size
def preview(d,desc):
 p,w,h,depth,o,n,pal,clut=desc
 if depth==5 and clut==3 and w*h<=n:
  rgba=d[o+n:o+n+1024]
  lut=bytearray(256)
  for j in range(256):
   slot=(j&~24)|((j&8)<<1)|((j&16)>>1)
   r,g,b,a=rgba[4*slot:4*slot+4]
   lut[j]=min(255,(r+g+b)*a//384)
  return Image.frombytes('L',(w,h),d[o:o+w*h].translate(bytes(lut)))
 if depth==4 and w*h<=2*n:
  n=w*h//2
  plane=bytearray(w*h)
  plane[0::2]=bytes((x&15)*17 for x in d[o:o+n])
  plane[1::2]=bytes((x>>4)*17 for x in d[o:o+n])
  return Image.frombytes('L',(w,h),bytes(plane))
if __name__=='__main__':
 for a in sys.argv[1:]:
  if not a.isnumeric():continue
  d=(source/f'{int(a):04}.bin').read_bytes()
  for i,desc in enumerate(pictures(d)):
   pic=preview(d,desc)
   print(a,i,desc)
   if pic and '--write' in sys.argv:pic.save(source/f'{a}_{i}.png')
