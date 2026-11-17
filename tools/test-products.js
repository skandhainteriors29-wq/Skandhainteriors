// Clicks every design (grid + strip), arrows and tabs on every product page; checks related products never cross interior/exterior.
// Run from project root: NODE_PATH=<jsdom dir> node tools/test-products.js
const {JSDOM}=require('jsdom');const fs=require('fs'),path=require('path');const root=process.cwd();
const js=fs.readFileSync(path.join(root,'js','site.min.js'),'utf8');const data=JSON.parse(fs.readFileSync(path.join(root,'tools','data','products.json'),'utf8')).products;
const pages=[];(function walk(d){for(const f of fs.readdirSync(d)){const p=path.join(d,f);if(fs.statSync(p).isDirectory())walk(p);else if(f==='index.html'&&p.split(path.sep).length-root.split(path.sep).length===4)pages.push(p)}})(path.join(root,'products'));
const segOf={};for(const f of pages){const h=fs.readFileSync(f,'utf8');const m=h.match(/<p class="pcat"><a href="\/products\/(interior|exterior)\/"/);const u='/'+path.relative(root,path.dirname(f)).split(path.sep).join('/')+'/';segOf[u]=m&&m[1]}
let clicks=0,bad=0,wa=0;
for(const f of pages){
 const h=fs.readFileSync(f,'utf8').replace(/<script[^>]*src=[^>]*><\/script>/g,'').replace(/<link rel="stylesheet"[^>]*>/,'');
 const dom=new JSDOM(h,{runScripts:'outside-only',url:'https://x.test/',pretendToBeVisual:true});dom.window.eval(js);const d=dom.window.document;
 const img=d.getElementById('pg-img'),name=d.querySelector('h1').textContent,cap=d.getElementById('pg-name');const fail=m=>{bad++;console.log('FAIL',name,m)};
 const cards=[...d.querySelectorAll('.dcard')],thumbs=[...d.querySelectorAll('.dthumb')];
 if(cards.length&&cards.length!==thumbs.length)fail('grid/strip count');
 for(const b of cards.concat(thumbs)){clicks++;b.click();const s=b.getAttribute('data-src');
  if(img.getAttribute('src')!==s||!fs.existsSync(path.join(root,s.split('?')[0]))||cap.textContent!==b.dataset.name)fail('select '+b.dataset.name);
  if(!fs.existsSync(path.join(root,b.querySelector('img').getAttribute('src').split('?')[0])))fail('tile image');
  const href=decodeURIComponent(d.getElementById('pg-wa').getAttribute('href'));if(!href.startsWith('https://wa.me/919363777836?text=')||!href.includes(b.dataset.name))fail('wa '+b.dataset.name)}
 if(cards.length>1){const nx=d.querySelector('.pg-next'),pv=d.querySelector('.pg-prev');for(let i=0;i<cards.length+1;i++)nx.click();pv.click();if(!img.getAttribute('src'))fail('arrows')}
 for(const t of d.querySelectorAll('.pg-tab')){t.click();const vis=cards.filter(c=>!c.hidden);if(t.dataset.g&&(vis.length!==+t.querySelector('span').textContent||!vis.some(c=>c.getAttribute('aria-pressed')==='true')))fail('tab '+t.dataset.g)}
 const me='/'+path.relative(root,path.dirname(f)).split(path.sep).join('/')+'/';
 const rel=[...d.querySelectorAll('.pp~section .pcard .pimg')].map(a=>a.getAttribute('href'));
 for(const r of rel){if(segOf[r]!==segOf[me])fail('related crosses interior/exterior: '+r)}
 wa+=d.querySelectorAll('a[href*="wa.me/919363777836"]').length;
 console.log(name.padEnd(30),String(cards.length||1).padStart(4),'designs  related',rel.length,segOf[me]);
}
// interior / exterior listing pages must only list their own side
for(const seg of ['interior','exterior']){const h=fs.readFileSync(path.join(root,'products',seg,'index.html'),'utf8');const links=[...new Set([...h.matchAll(/class="pimg" href="([^"]+)"/g)].map(m=>m[1]))];
 const wrong=links.filter(u=>segOf[u]!==seg);if(wrong.length){bad++;console.log('FAIL',seg,'page lists',wrong)}console.log(seg,'page:',links.length,'products, wrong side:',wrong.length)}
for(const cat of fs.readdirSync(path.join(root,'products'))){const f=path.join(root,'products',cat,'index.html');if(!fs.existsSync(f)||cat==='interior'||cat==='exterior')continue;
 const links=[...new Set([...fs.readFileSync(f,'utf8').matchAll(/class="pimg" href="([^"]+)"/g)].map(m=>m[1]))];const sides=new Set(links.map(u=>segOf[u]));if(sides.size>1){bad++;console.log('FAIL category mixes sides',cat)}}
console.log('products',pages.length,'clicks',clicks,'whatsapp links',wa,'failures',bad);process.exit(bad?1:0);
