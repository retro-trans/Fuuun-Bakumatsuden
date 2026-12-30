"""Time local speech for human review. Never writes audio or approved translations."""
import os,sys,site,argparse
from pathlib import Path
from records import save,source
from pss import original,audio16,PATHS

def run(args):
    cache=Path.home()/'.cache/huggingface/hub'
    model_dir=next((cache/args.model/'snapshots').glob('*/model.bin')).parent
    env=[str(p) for folder in site.getsitepackages() for p in Path(folder).glob('nvidia/*/bin')]
    os.environ['PATH']=os.pathsep.join(env+[os.environ['PATH']])
    from faster_whisper import WhisperModel
    model=WhisperModel(str(model_dir),device=args.device,compute_type='int8_float16' if args.device=='cuda' else 'int8',
                       local_files_only=True,cpu_threads=4)
    for name in args.movies:
        mono=audio16(original(name))
        parts,_=model.transcribe(mono,language='ja',beam_size=5,word_timestamps='kotoba' not in args.model,
                      vad_filter=True,condition_on_previous_text=False)
        rows=[dict(start=round(s.start,3),end=round(s.end,3),jp=s.text.strip(),
                   confidence=round(s.avg_logprob,3),
                   words=[[float(w.start),float(w.end),w.word] for w in s.words or []]) for s in parts]
        out=source/f'{name}.{args.model.split("--")[-1]}.json'
        print(name,len(mono)/16000,len(rows),out,[(r['start'],r['end']) for r in rows[:3]],flush=True)
        if args.write:save(out,rows)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('movies',nargs='+',choices=list(PATHS))
    p.add_argument('--model',choices=['models--kotoba-tech--kotoba-whisper-v2.0-faster','models--Systran--faster-whisper-large-v3'],
                   default='models--Systran--faster-whisper-large-v3')
    p.add_argument('--device',choices=['cpu','cuda'],default='cuda')
    p.add_argument('--write',action='store_true')
    run(p.parse_args())
