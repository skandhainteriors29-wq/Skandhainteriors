// Clicks every design chip, thumbnail and arrow on every product page.  NODE_PATH=<jsdom dir> node tools/test-products.js
const {JSDOM}=require('jsdom');const fs=require('fs'),path=require('path');const root=process.cwd();
const js=fs.readFileSync(path.join(root,'js','site.min.js'),'utf8');
const pages=[];(function walk(d){for(const f of fs.readdirSync(d)){const p=path.join(d,f);if(fs.statSync(p).isDirectory())walk(p);else if(f==='index.html'&&p.split(path.sep).length-root.split(path.sep).length===4)pages.push(p)}})(path.join(root,'products'));
let chips=0,bad=0,thumbs=0,wa=0;
for(const f of pages){
 const h=fs.readFileSync(f,'utf8').replace(/<script[^>]*src=[^>]*><\/script>/g,'').replace(/<link rel="stylesheet"[^>]*>/,'');
 const dom=new JSDOM(h,{runScripts:'outside-only',url:'https://x.test/',pretendToBeVisual:true});dom.window.eval(js);const d=dom.window.document;
 const img=d.querySelector('.gallery-main img');const name=d.querySelector('h1').textContent;
 const sw=[...d.querySelectorAll('.swatch')];const names=new Set();
 for(const b of sw){chips++;b.click();const src=b.getAttribute('data-src');
  if(img.getAttribute('src')!==src||b.getAttribute('aria-pressed')!=='true'||!fs.existsSync(path.join(root,src))){bad++;console.log('CHIP FAIL',name,b.textContent)}
  if(!b.textContent.trim()){bad++;console.log('EMPTY CHIP',name)}
  const key=(b.closest('.swatches').previousElementSibling||{}).textContent+'|'+b.textContent; if(names.has(key)){bad++;console.log('DUP CHIP',name,b.textContent)} names.add(key)}
 const th=[...d.querySelectorAll('.thumbs a')];for(const a of th){thumbs++;a.click();if(img.getAttribute('src')!==a.getAttribute('href')||!fs.existsSync(path.join(root,a.getAttribute('href')))){bad++;console.log('THUMB FAIL',name)}}
 const nx=d.querySelector('.s-next');if(th.length>1&&!nx){bad++;console.log('NO ARROWS',name)}
 for(const a of d.querySelectorAll('a[href*="wa.me"]')){wa++;if(!/^https:\/\/wa\.me\/919363777836\?text=/.test(a.getAttribute('href'))){bad++;console.log('WA FAIL',name)}}
 console.log(name.padEnd(30),'chips',String(sw.length).padStart(4),'photos',th.length);
}
console.log('products',pages.length,'chips clicked',chips,'thumbnails',thumbs,'whatsapp links',wa,'failures',bad);process.exit(bad?1:0);
