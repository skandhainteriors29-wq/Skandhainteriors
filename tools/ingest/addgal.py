"""Add room/application photos to a family: addgal.py <family-id> <img> [<img> ...]"""
import sys,os,json
from PIL import Image
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..'))
fam=sys.argv[1];cat_p=os.path.join(ROOT,'tools','data','new_catalog.json');cat=json.load(open(cat_p))
g=[]
for k,f in enumerate(sys.argv[2:],1):
    im=Image.open(f).convert('RGB');im.thumbnail((1400,1400),Image.LANCZOS)
    rel='assets/images/products/%s-room-%d.jpg'%(fam,k);im.save(os.path.join(ROOT,rel),quality=80,optimize=True,progressive=True)
    g.append({'image':rel,'w':im.width,'h':im.height})
cat[fam]['gallery']=g;json.dump(cat,open(cat_p,'w'),indent=1,ensure_ascii=False);print(fam,len(g),'room photos')
