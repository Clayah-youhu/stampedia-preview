"""Build Stampedia with canonical Colnect thumbnail references. No CAPI calls."""
import json, pathlib, re, hashlib
from collections import Counter
R = pathlib.Path(__file__).resolve().parents[1]
s = (R/'index.html').read_text()
m = re.search(r'\bconst archiveData\s*=\s*', s)
assert m
arc, end = json.JSONDecoder().raw_decode(s[m.end():])
assert len(arc) == 5065 and len({r['id'] for r in arc}) == len(arc)
raw = json.loads((R/'stamps_clean.json').read_text())
def key(r):
    return hashlib.sha256(json.dumps(r,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
fields=set(raw[0])
by={key({k:a[k] for k in fields}):a for a in arc}
assert len(raw)==len(by)==len(arc) and set(by)=={key(r) for r in raw}
def photo(url):
    if not isinstance(url,str): return None
    m = re.fullmatch(r'https://i\.colnect\.net/(?:images/)?t/(\d{1,7})(?:/(\d{3}))?/(\d{3})/([^/?#<>\s]+\.(?:jpe?g|png|webp))',url,re.I)
    if not m: return None
    head, middle, last, slug = m.groups()
    prefix = str(int(head + (middle or '')))
    return prefix+'/'+last,'https://i.colnect.net/images/t/'+prefix+'/'+last+'/'+slug
manual=set()
for e in json.loads((R/'image_cache.json').read_text()):
    i=e.get('record_key')
    p=photo(e.get('image_url'))
    if e.get('approved') is True and i in by and p and i not in manual:
        by[i]['front_thumb_url']=p[1]; manual.add(i)
normalized=0
pictures=Counter()
for a in arc:
    p=photo(a.get('front_thumb_url'))
    if p:
        if a['front_thumb_url']!=p[1]: normalized+=1
        a['front_thumb_url']=p[1]
        a['catalog_picture']=p[0]
        pictures[p[0]]+=1
for a in arc:
    if pictures[a.get('catalog_picture')]>1:a.pop('catalog_picture',None)
def emit(obj): return json.dumps(obj,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
s=s[:m.end()]+emit(arc)+s[m.end()+end:]
def replace(old,new,count=1):
    global s
    assert s.count(old)==count,old[:70]
    s=s.replace(old,new)
old_pool="{ const used=new Set(featuredSpecimens.map(x=>x.front_thumb_url)); for(const x of approvedCacheSpecimens){if(!used.has(x.front_thumb_url)){featuredSpecimens.push(x);used.add(x.front_thumb_url);}} }"
replace(old_pool, """const localGalleryFallback = featuredSpecimens.slice();
    const galleryGroups = new Map();
    for(const a of archiveData.filter(a=>a.catalog_picture)){
      if(!galleryGroups.has(a.country)) galleryGroups.set(a.country,[]);
      galleryGroups.get(a.country).push(a);
    }
    const galleryLanes=[...galleryGroups.values()];
    const stampedGallery=[];
    for(let i=0;i<Math.max(0,...galleryLanes.map(l=>l.length));i++){
      for(const lane of galleryLanes){if(i<lane.length)stampedGallery.push(lane[i]);}
    }
    if(stampedGallery.length) featuredSpecimens.splice(0,featuredSpecimens.length,...stampedGallery,...localGalleryFallback);""")
replace("1,138 ARCHIVE SPECIMENS", f'{sum(1 for a in arc if a.get("catalog_picture"))+28:,} GALLERY SPECIMENS')
replace("const chosen=featuredSpecimens[((day%featuredSpecimens.length)+featuredSpecimens.length)%featuredSpecimens.length];","""let chosen=localGalleryFallback[((day%localGalleryFallback.length)+localGalleryFallback.length)%localGalleryFallback.length];
for(let i=0;i<Math.min(3,stampedGallery.length);i++){
  const candidate=stampedGallery[(day+i)%stampedGallery.length];
  const loaded=await new Promise(resolve=>{
    const probe=new Image();
    const timer=setTimeout(()=>resolve(false),2200);
    probe.onload=()=>{clearTimeout(timer);resolve(true)};
    probe.onerror=()=>{clearTimeout(timer);resolve(false)};
    probe.src=candidate.front_thumb_url;
  });
  if(loaded){chosen=candidate;break;}
}""")
replace("chosen.cache_approved ?","chosen.catalog_picture ?")
replace("host.querySelectorAll('button').forEach(b=>b.onclick=()=>document.getElementById('analytics-flag-tabs').dispatchEvent(new CustomEvent('analytics-country-select',{detail:{country:chosen.country}})));","""host.querySelectorAll('button').forEach(b=>{
  if(chosen.catalog_picture){
    if(b.classList.contains('daily-inspect'))b.textContent='View this stamp in the Museum ↗';
    b.setAttribute('aria-label','View this stamp in the Museum');
    b.onclick=()=>inspectStampAndGoMuseum(chosen.id);
  }else b.onclick=()=>document.getElementById('analytics-flag-tabs').dispatchEvent(new CustomEvent('analytics-country-select',{detail:{country:chosen.country}}));
});
if(chosen.catalog_picture)host.querySelector('small').textContent='Colnect image · Stampedia archive';""")
# Rename the Analytics chart headings without changing figures or layout.
replace('<h3>Annual records and theme trends</h3>', '<h3>Annual Stamp Issues by Theme (2000–2026)</h3>')
replace('<small>THEME BREAKDOWN</small><div class="analytics-donut">', '<h3>Share of Catalogued Stamps by Theme</h3><div class="analytics-donut">')
replace('<h3>Country / Postal Region × Class</h3>', '<h3>Stamp Counts by Region and Category (Theme, Emission &amp; Print)</h3>')
replace('<h3>Denomination × Country / Postal Region</h3>', '<h3>Stamp Denominations by Region (in Approx. HKD, Log Scale)</h3>')
replace('<h3>Timeline</h3><div id="archiveTimeline">', '<h3>Major HK &amp; Global Philatelic Milestones (2000–2026)</h3><div id="archiveTimeline">')
replace('aria-label="Stacked annual theme counts"', 'aria-label="Annual Stamp Issues by Theme (2000–2026)"')
replace('aria-label="Dot plot of face values by country or postal region in approximate HKD"', 'aria-label="Stamp Denominations by Region (in Approx. HKD, Log Scale)"')
# Reuse 72 tiles in the spatial gallery and load only the current field.
replace('const N=Math.min(24,data.length),nodes=[];', 'const N=Math.min(72,data.length),nodes=[];let spare=0;')
replace("n.loaded=false;n.ready=false;n.failed=false;n.b.hidden=true;", "n.loaded=false;n.ready=false;n.failed=false;n.retries=0;n.b.hidden=true;")
replace("im.onerror=()=>{n.failed=true;n.b.hidden=true;dirty=true;start()};", """im.onerror=()=>{
  if(im.getAttribute('src')!==n.d.front_thumb_url)return;
  n.failed=true;n.b.hidden=true;
  if(n.retries<2 && data.length>N){
    const used=new Set(nodes.map(tile=>tile.index));
    for(let j=0;j<data.length;j++){
      const replacement=(offset+N+spare++)%data.length;
      if(used.has(replacement))continue;
      const tries=n.retries+1;
      assign(n,replacement);n.retries=tries;break;
    }
  }
  dirty=true;start();
};""")
replace("offset=(offset+7)%data.length;nodes.forEach", "offset=(offset+N)%data.length;spare=0;nodes.forEach")
out=R/'_site';out.mkdir(exist_ok=True)
(out/'index.html').write_text(s);(out/'.nojekyll').touch()
print(f'{len(arc)} catalogue records; {normalized} URL paths repaired; {sum(1 for a in arc if a.get("catalog_picture"))} unique catalogue images eligible for gallery; {len(manual)} manual overrides; no API calls.')
