"""Read the SLPM-65813 PSS pack layout. All offsets are within one movie."""
import struct,hashlib
from disc import ROOT,files,read
from records import load

INDEX=load(ROOT/'docs/movie_index.json')
PATHS={k.split('/')[-1][:-4]:k for k in INDEX}

def original(name):
    key=PATHS[name]
    p,n=files[key]
    data=read(p,n)
    if hashlib.sha256(data).hexdigest()!=INDEX[key]['sha256']:raise ValueError(key)
    return data

def packets(data):
    pos=0
    while pos<len(data):
        if data[pos:pos+3]!=b'\0\0\1':raise ValueError(('PSS header',pos))
        tag=data[pos+3]
        if tag==0xb9:
            if pos+4!=len(data):raise ValueError('Early end')
            return
        if tag==0xba:
            pos+=14+(data[pos+13]&7)
            continue
        end=pos+6+int.from_bytes(data[pos+4:pos+6],'big')
        if tag in (0xbd,0xe0):
            start=pos+9+data[pos+8]
            if tag==0xbd:
                if data[start]!=0xff or data[start+1]!=0xa0:raise ValueError('Private stream')
                start+=4
            if not pos+9<=start<=end<=len(data):raise ValueError(pos)
            yield tag,pos,start,end
        elif tag not in (0xbb,0xbe):raise ValueError((tag,pos))
        pos=end
    raise ValueError('Missing end marker')

def elementary(data,stream):
    return b''.join(data[start:end] for tag,_,start,end in packets(data) if tag==stream)

def audio16(data):
    """In-memory mono speech input. Disc PCM alternates 512-byte channel blocks."""
    import numpy as np
    raw=elementary(data,0xbd)
    # E08 ends one PCM sample short. Discard the incomplete stereo block
    # for local speech analysis only, leaving the original packets untouched.
    if len(raw)==4248574+40 and hashlib.sha256(data).hexdigest()==INDEX[PATHS['E08']]['sha256']:
        if struct.unpack_from('<I',raw,36)[0]!=4248576:raise ValueError('E08 length')
        raw=raw[:36]+struct.pack('<I',4247552)+raw[40:40+4247552]
    if (raw[:4]!=b'SShd' or raw[32:36]!=b'SSbd' or
        struct.unpack_from('<5I',raw,4)!=(24,1,48000,2,512) or
        struct.unpack_from('<I',raw,36)[0]!=len(raw)-40):
        raise ValueError('Unexpected PCM layout')
    pcm=np.frombuffer(raw,'<i2',offset=40).reshape(-1,2,256)
    mono=pcm.mean(axis=1,dtype=np.float32).ravel()/32768
    kernel=np.sinc(np.arange(-36,37)*.30)*np.hanning(73)
    return np.convolve(mono,(kernel/kernel.sum()).astype('f4'),mode='same')[::3].copy()
