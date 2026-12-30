import glob,struct,collections,re
import sys,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
source=ROOT/'work/source'
ISO,=[*ROOT.glob('*.iso')]
SHA='31b133b71f438c6c9cbcddff5205fae6f4b005fddb7c04d8981b2d6a5d46109b'
def check():
 with ISO.open('rb') as inp:
  if hashlib.file_digest(inp,'sha256').hexdigest()!=SHA: raise ValueError('Unexpected source ISO')
f=ISO.open('rb')
def read(x,n=256):f.seek(x);return f.read(n)
def u(d,i=0):return int.from_bytes(d[i:i+4],'little')
p=read(32768,2048)
files={}
def walk(x,n,path=''):
 d=read(x,n)
 i=0
 while i<len(d):
  if not d[i]:i=i//2048*2048+2048;continue
  a=d[i:i+d[i]];i+=len(a)
  if a[33]<2:continue
  name=path+a[33:33+a[32]].decode().split(';')[0]
  b=u(a,2)*2048;s=u(a,10)
  if a[25]&2:walk(b,s,name+'/')
  else:files[name]=(b,s)
walk(u(p,158)*2048,u(p,166))
def get(k):return read(*files[k])
toc=get('BUILD.TOC');elf=get('SLPM_658.13');dat,size=files['BUILD.DAT']
def hdr(i):return struct.unpack_from('<5I',toc,16+i*20)
def entry(i):return read(dat+hdr(i)[0]*2048,hdr(i)[1])
import ctypes as C
lib=C.CDLL(str(ROOT/'work/bin/ucl.dll'))
def unpack(d):
 if not d.startswith(b'\x00\xe9UCL\xff\x01\x1a'):return d
 assert d[12]==43
 pos=18;out=bytearray()
 while pos<len(d)-4:
  n,m=struct.unpack_from('>II',d,pos);pos+=8
  assert 0<m<=n<=16384 and pos+m<=len(d)
  raw=d[pos:pos+m];pos+=m
  if n!=m:
   buf=C.create_string_buffer(n);length=C.c_uint(n)
   rc=lib.ucl_nrv2b_decompress_safe_le32(raw,m,buf,C.byref(length),None)
   assert rc==0 and length.value==n,(rc,n,length.value)
   raw=buf.raw
  out.extend(raw)
 assert d[pos:]==bytes(4)
 return bytes(out)
def export(write=False):
 if write:check()
 meta=[]
 for i in range(u(toc)):
  sector,n,sectors,movie,expanded=hdr(i)
  rec=dict(index=i,sector=sector,size=n,sectors=sectors,movie=movie,expanded=expanded)
  meta.append(rec)
  if movie:
   rec['file']=[k for k,v in files.items() if v[1]==n and k.endswith('.PSS')]
   continue
  assert n<=sectors*2048 and (sector+sectors)*2048<=size
  d=unpack(entry(i))
  assert len(d)==(expanded or n),i
  rec.update(sha256=hashlib.sha256(d).hexdigest(),tim2=d.count(b'TIM2'),prefix=d[:8].hex())
  if i in [0,1,2,461,500,964,1815]:print(rec)
  if write:(source/f'{i:04}.bin').write_bytes(d)
 print(len(meta),sum(r.get('tim2',0) for r in meta),sum(r['movie'] for r in meta))
 if write:
  (source/'inventory.json').write_text(json.dumps(dict(sha256=SHA,iso_files=files,entries=meta),indent=1))
  (source/'game.elf').write_bytes(elf)
if __name__=='__main__':export('--write' in sys.argv)
