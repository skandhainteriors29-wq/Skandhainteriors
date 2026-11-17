"""Artificial Plants: one collection, one entry per design, from the client's 92-page catalogue.
Input: tools/data/plants_records.json (page, full code, raw height text, crop path). Output: new_catalog.json['artificial-plants'].
The last number of each catalogue code looks like a price, so the site shows the code without it (full code kept in 'code_full')."""
import json,os,re,sys
from PIL import Image
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..'))
recs=json.load(open(os.path.join(ROOT,'tools','data','plants_records.json')))
def parse(raw):
    t=raw.replace('HEIGHT','').replace('Height','').strip(' :-')
    m=re.search(r'(\d+(?:\.\d+)?)\s*\.?\s*ft',t,re.I)
    h=('%s ft'%m.group(1)) if m else ''
    pot='With pot' if re.search(r'with\s*pot',t,re.I) else 'Pot may vary' if re.search(r'may\s*vary',t,re.I) else 'Without pot' if re.search(r'without\s*pot',t,re.I) else ''
    w=re.search(r'Weight\s*:?\s*(\d+\s*kg)',t,re.I)
    return h,pot,(w.group(1).replace(' ','') if w else '')
def short(code):
    parts=code.split('-')
    return '-'.join(parts[:-1]) if len(parts)>=3 and parts[-1].isdigit() else code
GROUP=lambda code,pot:'Large trees' if code.startswith('AGBT') or not pot else {'With pot':'Plants with pot','Pot may vary':'Plants (pot may vary)','Without pot':'Trees (without pot)'}.get(pot,'Other plants')
cat=json.load(open(os.path.join(ROOT,'tools','data','new_catalog.json')))
ds=[];seen=set();flags=[]
for r in recs:
    code=r['code'];s=short(code)
    if s in seen: flags.append('duplicate short code %s (page %s)'%(s,r['page']));continue
    seen.add(s)
    h,pot,w=parse(r['height'])
    if not h: flags.append('height not readable: %s page %s'%(code,r['page']))
    im=Image.open(r['image']).convert('RGB')
    if max(im.size)>1100: im.thumbnail((1100,1100),Image.LANCZOS)
    rel='assets/images/products/artificial-plants-%s.jpg'%s.lower()
    im.save(os.path.join(ROOT,rel),quality=78,optimize=True,progressive=True)
    note=' · '.join(x for x in [('Height %s'%h) if h else '',pot,('Weight %s'%w) if w else ''] if x)
    ds.append({'name':s,'code_full':code,'page':r['page'],'height':h,'pot':pot,'weight':w,'note':note,'group':GROUP(code,pot),'image':rel,'w':im.width,'h':im.height})
cat['artificial-plants']={'designs':ds}
json.dump(cat,open(os.path.join(ROOT,'tools','data','new_catalog.json'),'w'),indent=1,ensure_ascii=False)
print(len(ds),'plant designs;',len(flags),'flags');print('\n'.join(flags))
