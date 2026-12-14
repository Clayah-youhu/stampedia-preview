"""Build Pages without calling CAPI. Only manually approved cache rows are admitted."""
import json, hashlib, re, pathlib, shutil
from urllib.parse import urlsplit
R=pathlib.Path(__file__).resolve().parents[1]
records=json.loads((R/'stamps_clean.json').read_text())
assert len(records)==5065
# Fingerprint entire record to avoid ambiguous title-based IDs.
def key(r): return hashlib.sha256(json.dumps(r,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
by_key={key(r):r for r in records}
cache=json.loads((R/'image_cache.json').read_text())
assert isinstance(cache,list)
rows=[]; seen=set(); used=set()
for entry in cache:
    k=entry.get('record_key'); url=entry.get('image_url',''); p=urlsplit(url)
    if entry.get('approved') is not True or k not in by_key: continue
    if p.scheme!='https' or p.hostname!='i.colnect.net' or p.username or p.password or p.query or p.fragment: continue
    if not re.fullmatch(r'/images/[a-z]/(?:\d+/)+[^/]+\.(?:jpg|jpeg|png|webp)',p.path,re.I): continue
    # The picture path, excluding descriptive filename, identifies the image.
    pic=p.path.rsplit('/',1)[0].split('/',3)[-1]
    if pic in seen or k in used: continue
    seen.add(pic);used.add(k)
    r=dict(by_key[k]);r.update(front_thumb_url=url,cache_approved=True);rows.append(r)
s=(R/'index.html').read_text()
encoded=json.dumps(rows,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
s,n=re.subn(r'/\* CACHE_START \*/.*?/\* CACHE_END \*/',lambda _: '/* CACHE_START */ '+encoded+' /* CACHE_END */',s,flags=re.S)
assert n==1
out=R/'_site';out.mkdir(exist_ok=True);(out/'index.html').write_text(s);(out/'.nojekyll').touch()
print(f'Built website: {len(records)} records; {len(rows)} approved cache entries; no API calls.')
