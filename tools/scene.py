"""Preflight a reviewed dialogue table. One English line per original slot.

Read from standard input. Use | for an explicit break, ~ for an empty or
null entry. A full table is required when writing. The default is read only.
"""
import argparse
import sys
from records import EN, GROUPS, split, join, save, load
from disc import entry, hdr, unpack
from archive import repack
from vwf import dialogue_width

def wrap(text):
    if '|' in text:
        return text.split('|')
    if dialogue_width(text) <= 480:
        return [text]
    choices = []
    for i,c in enumerate(text):
        if c != ' ':
            continue
        a,b = text[:i],text[i+1:]
        x,y = dialogue_width(a),dialogue_width(b)
        if max(x,y) > 480:
            continue
        cost = abs(x-y)
        if a.endswith(('.', '!', '?')):
            cost -= 180
        if a.endswith(','):
            cost -= 90
        if b.split()[0].lower() in {'or','and','but','so','when','if','because','that','to','in','of','for','with','from'}:
            cost -= 60
        if a.split()[-1].lower() in {'a','an','the','and','or','so','if','to','in','of','for','with','my','your','our','his','her','their','from'}:
            cost += 150
        choices.append((cost,a,b))
    return list(min(choices)[1:]) if choices else [text]

def review(index, draft, write=False, show=False):
    if GROUPS.get(index) != 'dialogue':
        raise ValueError(index)
    original = unpack(entry(index))
    rows = list(split(index, original))
    print(index, len(draft), 'of',len(rows), 'slots')
    changes = {}
    errors = []
    widths = []
    for j,text in enumerate(draft):
        r=rows[j]
        if not r or r['status']=='empty':
            if text!='~':
                raise ValueError(('Reserved slot',j))
            continue
        if text=='~' or not text.isascii() or not text or text!=text.strip() or '  ' in text:
            raise ValueError((j,text))
        if len(r['tokens'])!=1 or r['speaker'] is None or '%' in text:
            raise ValueError(r['id'])
        lines=wrap(text)
        span=max(map(dialogue_width,lines))
        if span>480 or len(lines)>2 or any(not s or not s.isprintable() or s.strip()!=s for s in lines):
            errors.append((j,span,text))
        if show or j==0 or j==len(draft)-1 or span>=460:
            print(j,r['speaker'],span,'|'.join(lines))
        widths.append(span)
        changes[r['id']]={**r,'en':r['tokens'][0]+'\n'.join(lines),'status':'reviewed'}
    if len(draft)!=len(rows) or errors:
        raise ValueError(('Check count and widths',errors))
    updated=join(index,rows,changes)
    for r in split(index,updated):
        if r and r['id'] in changes:
            assert r['jp']==changes[r['id']]['en']
    packed=repack(index,updated)
    if len(packed)>hdr(index)[2]*2048:
        raise ValueError((index,len(packed),'exceeds sectors',hdr(index)[2]))
    print('English',len(changes),'max width',max(widths),'bytes',len(original),'->',len(updated),
          'stored',len(packed),'of',hdr(index)[2]*2048)
    path=EN/f'D{index}.json'
    records=list(changes.values())
    if path.exists():
        previous=load(path)
        if previous!=records:
            raise ValueError('Existing translation differs, review it before replacing.')
    if write:
        save(path,records)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('index',type=int)
    parser.add_argument('--write',action='store_true')
    parser.add_argument('--show',action='store_true')
    args=parser.parse_args()
    review(args.index,sys.stdin.read().splitlines(),args.write,args.show)
