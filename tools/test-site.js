// Run from the project root:  NODE_PATH=<folder with jsdom> node tools/test-site.js
const {JSDOM}=require('jsdom');const fs=require('fs'),path=require('path');const root=process.cwd();let bad=0;const files=[];
(function walk(d){for(const f of fs.readdirSync(d)){const p=path.join(d,f);if(['local-only','tools','node_modules','assets','.git'].includes(f))continue;if(fs.statSync(p).isDirectory())walk(p);else if(f.endsWith('.html')&&f!=='OPEN-WEBSITE.html'&&!/^google[0-9a-f]+\.html$/.test(f))files.push(p)}})(root);
const exists=h=>{const u=h.split('#')[0].split('?')[0];if(!u)return true;const p=path.join(root,u);return (fs.existsSync(p)&&fs.statSync(p).isFile())||fs.existsSync(path.join(p,'index.html'))};
const titles=new Set();
for(const f of files){const d=new JSDOM(fs.readFileSync(f,'utf8')).window.document;const t=d.title;
 if(titles.has(t)&&!f.endsWith('404.html')){console.log('dup title',t);bad++}titles.add(t);
 if(d.querySelectorAll('h1').length!==1){console.log('h1 count',f);bad++}
 d.querySelectorAll('a[href]').forEach(a=>{const h=a.getAttribute('href');if(/^(https?:|mailto:)/.test(h))return;if(h.startsWith('tel:')){if(!/^tel:\+\d{11,13}$/.test(h)){console.log('badtel',f,h);bad++}return}if(h.startsWith('#')){if(!d.getElementById(h.slice(1))){console.log('badanchor',f,h);bad++}return}if(!exists(h)){console.log('broken',f,h);bad++}});
 d.querySelectorAll('a[target=_blank]').forEach(a=>{if(!/noopener/.test(a.rel)){console.log('noopener',f);bad++}});
 d.querySelectorAll('img').forEach(i=>{const s=i.getAttribute('src');if(!i.getAttribute('alt')&&!i.closest('button.swatch,button.dcard,button.dthumb')){console.log('noalt',f,s);bad++}if(!s.startsWith('http')&&!exists(s)){console.log('img',f,s);bad++}});
 // repeated product cards on one page
 const hrefs=[...d.querySelectorAll('.pcard .pimg')].map(a=>a.getAttribute('href'));if(new Set(hrefs).size!==hrefs.length){console.log('REPEATED product card',f);bad++}}
console.log('pages',files.length,'problems',bad);
const load=f=>{const h=fs.readFileSync(f,'utf8').replace(/<script[^>]*src=[^>]*><\/script>/g,'').replace(/<link rel="stylesheet"[^>]*>/,'');const dom=new JSDOM(h,{runScripts:'outside-only',url:'https://x.test/',pretendToBeVisual:true});dom.window.eval(fs.readFileSync(path.join(root,'js','site.min.js'),'utf8'));return dom.window};
let w=load(path.join(root,'index.html'));let d=w.document;const nb=d.getElementById('nav-toggle'),nav=d.getElementById('main-nav');
nb.click();console.log('menu opens',nav.classList.contains('open'));nb.click();console.log('menu closes',!nav.classList.contains('open'));
const form=d.getElementById('lead-form');let opened=0;w.open=()=>{opened++;return {}};
form.dispatchEvent(new w.Event('submit',{cancelable:true}));console.log('empty form blocked',d.querySelectorAll('.field[data-invalid=true]').length===5&&!opened);
const e=form.elements;e.name.value='Test';e.email.value='a@b.co';e.phone.value='9363777836';e.message.value='Need panels for my hall';e.consent.checked=true;form.dispatchEvent(new w.Event('submit',{cancelable:true}));console.log('valid form opens WhatsApp',opened===1);
const pf=files.find(x=>x.includes('charcoal-panels'+path.sep));w=load(pf);d=w.document;const img=d.getElementById('pg-img'),cards=[...d.querySelectorAll('.dcard')],s0=img.getAttribute('src');cards[5].click();
console.log('design card swaps photo',s0!==img.getAttribute('src')&&img.getAttribute('src')===cards[5].getAttribute('data-src')&&cards[5].getAttribute('aria-pressed')==='true');
const a=img.getAttribute('src');d.querySelector('.pg-next').click();console.log('next arrow',a!==img.getAttribute('src'));
console.log('whatsapp names design',decodeURIComponent(d.getElementById('pg-wa').href).includes(d.getElementById('pg-name').textContent));
const tab=d.querySelectorAll('.pg-tab')[2];tab.click();const vis=cards.filter(c=>!c.hidden);console.log('format tab filters',vis.length===+tab.querySelector('span').textContent&&vis.every(c=>c.dataset.g===tab.dataset.g));
process.exit(bad?1:0);
