"""Register one product family from cropped design photos.
usage: python3 tools/ingest/addfam.py <family-id> <crop-dir> <names.txt>
names.txt: one line per design: <crop-file-number> | <design name>   (lines starting with # ignored)
Writes compressed photos to assets/images/products/<family-id>-<slug>.jpg and records them in tools/data/new_catalog.json."""
import sys,os,json,re
from PIL import Image
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..'))
fam,cdir,nf=sys.argv[1:4]
slug=lambda s:re.sub(r'[^a-z0-9]+','-',s.lower()).strip('-')
cat_p=os.path.join(ROOT,'tools','data','new_catalog.json')
cat=json.load(open(cat_p)) if os.path.exists(cat_p) else {}
designs=[];seen=set()
for line in open(nf,encoding='utf-8'):
    line=line.strip()
    if not line or line.startswith('#'):continue
    num,name=[x.strip() for x in line.split('|',1)]
    s=slug(name);assert s not in seen,('duplicate name',name);seen.add(s)
    src=os.path.join(cdir,'%03d.jpg'%int(num))
    im=Image.open(src).convert('RGB')
    if max(im.size)>1400: im.thumbnail((1400,1400),Image.LANCZOS)
    rel='assets/images/products/%s-%s.jpg'%(fam,s)
    im.save(os.path.join(ROOT,rel),quality=80,optimize=True,progressive=True)
    designs.append({'name':name,'image':rel,'w':im.width,'h':im.height,'src':int(num)})
cat[fam]=cat.get(fam,{});cat[fam]['designs']=designs
json.dump(cat,open(cat_p,'w'),indent=1,ensure_ascii=False)
print(fam,len(designs),'designs')
