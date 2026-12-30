"""Inventory the original PSS movies without exporting audio or source footage."""
import argparse,hashlib,json,subprocess
from fractions import Fraction
from disc import files,read,ROOT
from records import save

def probe(path):
    offset,length=files[path]
    data=read(offset,length)
    if len(data)!=length or data[-4:]!=b'\x00\x00\x01\xb9':raise ValueError(path)
    fields='codec_name,width,height,r_frame_rate,nb_read_frames,field_order,start_time'
    p=subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-count_frames',
        '-show_entries','stream='+fields,'-of','json','-i','pipe:0'],
        input=data,capture_output=True,check=True)
    if p.stderr:raise ValueError((path,p.stderr[:250]))
    info,=json.loads(p.stdout)['streams']
    info.pop('side_data_list',None)
    frames=int(info.pop('nb_read_frames'))
    seconds=round(float(frames/Fraction(info['r_frame_rate'])),3)
    return dict(offset=offset,size=length,sha256=hashlib.sha256(data).hexdigest(),
                frames=frames,seconds=seconds,**info)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    movies={}
    for path in sorted(k for k in files if k.endswith('.PSS')):
        info=probe(path)
        print(path,info['frames'],info['seconds'],flush=True)
        movies[path]=info
    print(len(movies),'movies',sum(x['frames'] for x in movies.values()),'frames',
          round(sum(x['seconds'] for x in movies.values()),2),'seconds')
    if args.write:save(ROOT/'docs/movie_index.json',movies)
