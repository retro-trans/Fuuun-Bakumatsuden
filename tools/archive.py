"""Repack only changed UCL blocks in their original sector allocation."""
from disc import C,lib,struct,unpack,hdr,entry
def encode(raw,level):
    config=(C.c_int*9)(0,32,*([-1]*7))
    buf=C.create_string_buffer(len(raw)*2+512)
    n=C.c_uint(len(buf))
    rc=lib.ucl_nrv2b_99_compress(raw,len(raw),buf,C.byref(n),None,level,config,None)
    if rc:raise ValueError(('UCL',rc))
    return buf.raw[:n.value] if n.value<len(raw) else raw
def repack(i,d):
    old=entry(i)
    base=unpack(old)
    if not hdr(i)[4]:return d
    if base==d:return old
    blocks={}
    p=18
    while p<len(old)-4:
        n,m=struct.unpack_from('>II',old,p)
        blocks[len(blocks)]=old[p:p+8+m]
        p+=8+m
    for level in [7,10,None]:
        out=bytearray(old[:18])
        for j,x in enumerate(range(0,len(d),16384)):
            raw=d[x:x+16384]
            if level is None:
                # A dense thumbnail archive can gain a few bytes by choosing
                # NRV2B effort separately for each native 16 KiB block.
                candidates=[]
                if raw==base[x:x+16384]:candidates.append(blocks[j])
                for effort in range(1,11):
                    b=encode(raw,effort)
                    candidates.append(struct.pack('>II',len(raw),len(b))+b)
                out.extend(min(candidates,key=len))
            elif level==7 and raw==base[x:x+16384]:
                out.extend(blocks[j])
            else:
                b=encode(raw,level)
                out.extend(struct.pack('>II',len(raw),len(b))+b)
        out.extend(bytes(4))
        if unpack(bytes(out))!=d:raise ValueError(('decode',i))
        if len(out)<=hdr(i)[2]*2048:return bytes(out)
    raise ValueError((i,len(out),'exceeds sectors',hdr(i)[2]))
