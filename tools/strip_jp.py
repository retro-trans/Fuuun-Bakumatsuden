"""Only export approved fields from local bilingual records."""
from records import EN,load,save,sys
for f in EN.glob('*.json'):
    if f.name.endswith('.en.json'): continue
    rows=[{k:r[k] for k in ('id','sig','en','status')} for r in load(f) if r and r.get('en')]
    if any(not r['en'].isascii() for r in rows): raise ValueError(f)
    print(f.name,len(rows),rows[:1])
    if '--write' in sys.argv:save(f.with_suffix('.en.json'),rows)
