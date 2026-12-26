const $ = id => document.getElementById(id);
const initial = {
  format:'slides', palette:'jin-an-ta-yue', dynasty:'auto', look:'3d',
  'chinese-font':'clerical', 'english-font':'alegreya',
  'chinese-text-font':'song', 'english-text-font':'source-serif', cover:false, own:false
};
const fontKeys = Object.keys(initial).filter(key => key.endsWith('font'));
const state = {...initial};
let catalog, revision = 0, slide = 0, page = 1, pages = 1, pdf, timer, job;
const frames = {}, cache = new Map();
const groups = ['format','look','dynasty'];
const fileNames = {slides:'slides.qmd', site:'index.qmd', paper:'paper.qmd'};
const formats = {slides:'revealjs', site:'html', paper:'typst'};
const fonts = key => catalog.fonts[key.startsWith('english')?'english':'chinese'];
const resolve = key => fonts(key)[state[key]].like || state[key];
const family = name => 'Sample '+name.split('-').map(s=>s[0].toUpperCase()+s.slice(1)).join(' ');
const raw = url => fetch(url).then(r => {
  if (!r.ok) throw Error('Could not load '+url);
  return r;
});
function cached(url, load) {
  if (!cache.has(url)) cache.set(url,raw(url).then(load).catch(e=>{cache.delete(url);throw e}));
  return cache.get(url);
}
function message(text) {
  $('toast').textContent=text; $('toast').hidden=false;
  clearTimeout(timer); timer=setTimeout(()=>$('toast').hidden=true,2200);
}
async function copy(text) {
  try { await navigator.clipboard.writeText(text); message('Copied'); }
  catch { window.prompt('Copy this text',text); }
}
function addOption(parent,value,text) { parent.append(new Option(text,value)); }
function init() {
  for (const [key,label] of [['tang','Tang 唐'],['song','Song 宋'],['general','General']]) {
    const group=document.createElement('optgroup'); group.label=label;
    for(const [id,p] of Object.entries(catalog.palettes)) if(p.dynasty===key)
      addOption(group,id,p.name_zh+' · '+p.name_en);
    $('palette').append(group);
  }
  for(const key of fontKeys) for(const [id,f] of Object.entries(fonts(key)))
    addOption($(key),id,f.label_zh || f.family);
  for (const key of ['palette',...fontKeys]) {
    $(key).onchange=()=>{state[key]=$(key).value; update()};
  }
  for (const key of groups) for(const button of $(key).querySelectorAll('button'))
    button.onclick=()=>{state[key]=button.value;update()};
  $('paper').onclick=()=>$('paper').classList.toggle('zoom');
  $('cover').onchange=()=>{state.cover=$('cover').checked;update()};
  $('own').onchange=()=>{state.own=$('own').checked;update()};
  $('ownDemo').onclick=()=>{showOwn();$('format').scrollIntoView({block:'start'})};
  $('reset').onclick=()=>{Object.assign(state,initial);slide=0;$('paper').classList.remove('zoom');update()};
  $('share').onclick=()=>copy(location.href.split('#')[0]);
  for(const button of document.querySelectorAll('[data-copy]')) button.onclick=()=>copy($(button.dataset.copy).textContent);
  for(const [palette,label,look,ch,en] of [
    [initial.palette,'Saddle','3d',initial['chinese-font'],initial['english-font']],
    ['cui-jin-tuan-hua','Jade','3d','woodblock-song','cinzel'],
    ['lian-pu-wen-ying','Lotus','2d','song','crimson-pro'],
    ['xing-jin-wan-zhao','Night','2d','brush-kai','alegreya']
  ]) {
    const b=document.createElement('button'),swatch=document.createElement('span');
    const p=catalog.palettes[palette]; swatch.style.background=p.scheme==='light'?p.roles.heading:p.roles['title-bg'];
    b.append(swatch,label); b.title=p.name_zh+' · '+p.name_en;
    b.onclick=()=>{Object.assign(state,{palette,look,dynasty:'auto','chinese-font':ch,'english-font':en,own:false});update()};
    $('presets').append(b);
  }
  const ownPreset=document.createElement('button');
  ownPreset.textContent='Your images';ownPreset.title='A website with its own banner and logo';ownPreset.onclick=showOwn;
  $('presets').append(ownPreset);
  for (const [k,v] of new URLSearchParams(location.search)) {
    if(groups.includes(k) && [...$(k).querySelectorAll('button')].some(b=>b.value===v)) state[k]=v;
    if(['palette',...fontKeys].includes(k) && [...$(k).options].some(o=>o.value===v)) state[k]=v;
    if(k==='cover' || k==='own') state[k]=v==='true';
  }
  $('expand').onclick=()=>{
    const expanded=document.querySelector('.work').classList.toggle('expanded');
    const label=expanded?'Close expanded preview':'Expand preview';
    $('expand').setAttribute('aria-label',label); $('expand').title=label;
    document.body.style.overflow=expanded?'hidden':'';
    resize();
  };
  document.addEventListener('keydown',e=>{
    if(e.key==='Escape' && document.querySelector('.expanded')) $('expand').click();
  });
  new ResizeObserver(resize).observe($('stage'));
  $('prev').onclick=()=>navigate(-1); $('next').onclick=()=>navigate(1);
  update();
}
// The example in examples/custom-images, copied here by scripts/build_tutorial.py.
function showOwn() {
  Object.assign(state,initial,{format:'site',palette:'xing-yu-qing-ci',look:'simple',own:true});
  update();
}
const usesOwn = () => state.own && state.format==='site';
function resize() {
  const frame=$(state.format);
  if(state.format==='paper' || frame.hidden) return;
  const scale=$('stage').clientWidth/1280;
  frame.style.cssText='width:1280px;height:720px;transform:scale('+scale+')';
  if(state.format==='slides') frame.contentWindow.Reveal?.layout();
}
function pagination() {
  const slides=state.format==='slides';
  const num=slides?slide+1:page, total=slides?3:pages;
  $('pager').hidden=state.format==='site';
  $('position').textContent=num+' / '+total;
  $('prev').disabled=num<=1; $('next').disabled=num>=total;
  $('hint').textContent=slides?['Title slide','Section divider','Content slide'][slide]:
    state.format==='site'?'Scroll inside the website preview':'Click the PDF to zoom';
}
async function navigate(step) {
  if(state.format==='slides') {
    const reveal=$('slides').contentWindow.Reveal;
    if(step>0) reveal.next(); else reveal.prev();
  }
  if(state.format==='paper' && pdf) {page+=step;await showPage(revision)}
  pagination();
}
function getFrame(id) {
  if(!frames[id]) frames[id]=new Promise(resolveFrame=>{
    const frame=$(id);
    frame.onload=async()=>{
      const w=frame.contentWindow,doc=w.document;
      const style=doc.createElement('style'); style.id='live';doc.head.append(style);
      doc.addEventListener('click',e=>{if(e.target.closest('a')) e.preventDefault()});
      if(id==='slides') {
        if(!w.Reveal.isReady()) await new Promise(r=>w.Reveal.on('ready',r));
        w.Reveal.on('slidechanged',()=>{slide=w.Reveal.getSlidePastCount();pagination()});
      }
      resolveFrame(w);
    };
    frame.src='assets/'+id+'.html';
  });
  return frames[id];
}
function to64(bytes) {
  let value='';
  for(let i=0;i<bytes.length;i+=32768) value+=String.fromCharCode(...bytes.subarray(i,i+32768));
  return btoa(value);
}
async function pictures(palette,key,format) {
  const entries=(await cached('assets/art/'+palette+'.json',r=>r.json()))[key];
  const result={};
  await Promise.all(Object.entries(entries).map(async ([kind,svg])=>{
    if(kind==='section' && format!=='slides' || kind==='corner' && format==='site') return;
    for(const [match,id] of svg.matchAll(/{{([a-z0-9-]+)}}/g)){
      const bytes=await cached('assets/art/'+id+'.bin',async r=>to64(new Uint8Array(await r.arrayBuffer())));
      svg=svg.replace(match,bytes);
    }
    result[kind]=svg;
  }));
  return result;
}
function paintFrame(w,p,art,dynasty,ownCss) {
  const doc=w.document, root=doc.documentElement, ornate=Boolean(art);
  const names=fontKeys.map(resolve);
  const bands=p.colors.filter(c=>c!==p.roles['title-bg']);
  const band='linear-gradient(to right,'+p.roles['title-bg']+' 0% 93%,'+bands.map((c,i)=>c+' '+(93+i*7/bands.length)+'% '+(93+(i+1)*7/bands.length)+'%').join(',')+')';
  const url=svg=>'url("data:image/svg+xml;base64,'+btoa(svg)+'")';
  for(const name of [...root.classList]) if(name.startsWith('tang-')) root.classList.remove(name);
  root.classList.add('tang-'+p.scheme,'tang-heading-font','tang-text-font');
  if(!usesOwn()) root.classList.add('tang-title-banner');
  if(ornate) root.classList.add('tang-ornate','tang-title-art','tang-'+dynasty+'-'+state.look,'tang-'+state.look);
  if(state.cover && state.format==='site' && !usesOwn()) root.classList.add('tang-cover');
  const set=(k,v)=>root.style.setProperty('--tang-'+k,v);
  Object.entries(p.roles).forEach(([k,v])=>set(k,v));
  // Clerical and Wei stele use the reader's own font first, as in Quarto.
  // Clerical uses the same faces as the site itself (studio.css), so the two always match.
  const stack=key=>state[key]==='clerical'?'Clerical,ClericalWeb':[...Object.values(fonts(key)[state[key]].computer||{}).flat(),family(resolve(key))].map(f=>'"'+f+'"').join();
  set('heading-font',stack('english-font')+','+stack('chinese-font')+',serif');
  set('text-font',stack('english-text-font')+','+stack('chinese-text-font')+',serif');
  set('bands',band);
  set('seal-bg',p.art['seal-bg']);set('seal-text',p.art['seal-text']);
  set('seal',dynasty==='tang'?'"大\\a 唐"':'"大\\a 宋"');
  if(art){set('art-border',url(art.border));if(art.corner)set('art-corner',url(art.corner))}
  let css=[...new Set(names)].map(name=>'@font-face{font-family:"'+family(name)+'";src:url("fonts/'+name+'.ttf")}').join('');
  if(fontKeys.some(k=>state[k]==='clerical'))
    for(const rule of document.styleSheets[0].cssRules)
      if(rule instanceof CSSFontFaceRule && rule.style.fontFamily.includes('Clerical')) css+=rule.cssText.replace(/url\("?assets\//g,m=>m.replace('assets/',''));
  if(state.format==='slides'){
    const title=doc.querySelector('#title-slide'),sec=doc.querySelector('section.tang-section');
    title.dataset.backgroundColor=p.roles['title-bg'];sec.dataset.backgroundColor=p.roles['section-bg'];
    if(ornate) delete title.dataset.backgroundGradient; else title.dataset.backgroundGradient=band;
    if(ornate) css+='.tang-title-art .slide-background.quarto-title-block>.slide-background-content{background-image:'+url(art.title)+'!important}.tang-ornate .slide-background.tang-section>.slide-background-content{background-image:'+url(art.section)+'!important}';
    const target=slide;
    w.Reveal.sync();
    w.Reveal.slide(Math.min(target,1),Math.max(target-1,0));
  } else if(ornate) css+='.quarto-title-banner::before{background-image:'+url(art.title)+'}';
  doc.querySelector('.navbar-logo')?.remove();
  if(usesOwn()){
    css+=ownCss+'.quarto-title-block .quarto-title-banner{background-image:url(own/banner.jpg)}';
    const logo=doc.createElement('img');logo.className='navbar-logo';logo.src='own/logo.png';logo.alt='Sample logo';
    doc.querySelector('.navbar-brand').before(logo);
  }
  doc.getElementById('live').textContent=css;
  doc.fonts.ready.then(()=>w.Reveal?.layout());
}
function guide(){
  const id=state.format, name=fileNames[id],site=id==='site', own=usesOwn(), opts=['palette','decoration'];
  if(state.look!=='simple') opts.push('depth',...(state.dynasty==='auto'?[]:['dynasty']));
  opts.push(...fontKeys);
  const values={...state,decoration:state.look==='simple'?'simple':'ornate',depth:state.look};
  const format='format:\n  tang-'+formats[id]+':\n'+opts.map(k=>'    '+k+': '+values[k]).join('\n')+(own?'\n    css: styles.css':'');
  const sample=catalog.samples[name].replace('---\n','---\n'+(own?'title-block-banner: images/banner.jpg\n':state.cover && id!=='slides'?'cover: true\n':''));
  const file=site?sample:sample.replace('\n---\n','\n'+format+'\n---\n');
  const config=catalog.samples['_quarto.yml'].replace('  navbar:\n',own?'  navbar:\n    logo: images/logo.png\n':'  navbar:\n')+'\n'+format+'\n';
  $('filename').textContent=site?'_quarto.yml':name;
  $('yaml').textContent=site?config:file.slice(0,file.indexOf('\n---\n')+4);
  $('yamlNote').textContent=own?'The logo and theme go in _quarto.yml. The banner is named in index.qmd.':site?'The site settings go in _quarto.yml. The cover option goes in index.qmd.':'This is the header of the downloaded file. Replace the sample title with your own.';
  $('instructions').textContent=own?'Save index.qmd, _quarto.yml and styles.css beside _extensions. Make a folder named images there for banner.jpg and logo.png.':site?'Save both files in your folder beside _extensions. Keep the filenames as shown.':'Save '+name+' in the folder that now contains _extensions. It already includes these settings.';
  $('editing').textContent=site?'Edit index.qmd for the page content and _quarto.yml for the site theme.':'Open '+name+' in your editor and replace the sample text below the second --- line.';
  $('command').textContent='quarto preview'+(site?'':' '+name);
  $('finish').textContent='Press Ctrl+C to stop previewing. Run quarto render'+(site?'':' '+name)+' to create '+(site?'the _site folder.':id==='slides'?'slides.html and its supporting files.':'paper.pdf.');
  for(const a of $('downloads').children) URL.revokeObjectURL(a.href);
  $('downloads').replaceChildren();
  for(const [filename,data] of site?[[name,file],['_quarto.yml',config]]:[[name,file]]){
    const a=document.createElement('a');a.download=filename;a.href=URL.createObjectURL(new Blob([data],{type:'text/plain'}));a.textContent=filename+' ↓';$('downloads').append(a);
  }
  if(own) for(const filename of ['styles.css','banner.jpg','logo.png']){
    const a=document.createElement('a');a.download=filename;a.href='assets/own/'+filename;a.textContent=filename+' ↓';$('downloads').append(a);
  }
}
async function update(){
  const current=++revision,id=state.format,p=catalog.palettes[state.palette];
  const auto=p.dynasty==='song'?'song':'tang',dynasty=state.dynasty==='auto'?auto:state.dynasty;
  const query=new URLSearchParams(Object.entries(state).filter(([k,v])=>v!==initial[k]));
  if(location.protocol!=='file:')history.replaceState(null,'',location.pathname+(query.size?'?'+query:'')+location.hash);
  for(const key of ['palette',...fontKeys]) $(key).value=state[key];
  for(const key of groups) for(const b of $(key).querySelectorAll('button')) b.setAttribute('aria-pressed',b.value===state[key]);
  $('swatches').replaceChildren(...p.colors.map(c=>{const s=document.createElement('span');s.style.background=c;s.title=c;return s}));
  $('auto').textContent=state.dynasty==='auto'?'· '+(auto==='tang'?'Tang':'Song'):'';
  $('dynastyGroup').disabled=state.look==='simple';$('coverRow').hidden=id==='slides' || usesOwn();$('ownRow').hidden=id!=='site';$('own').checked=state.own;$('cover').checked=state.cover;
  $('coverRow').querySelector('span').textContent=id==='site'?'Tall homepage banner':'Separate cover page';
  $('fallback').hidden=fontKeys.every(k=>state[k]===resolve(k));
  $('stage').classList.toggle('pdf',id==='paper');
  $('pdfLink').hidden=true;
  $('deckLink').hidden=id!=='slides';
  $('pager').inert=true;
  for(const part of Object.keys(formats)) $(part).hidden=part!==id;
  $('status').hidden=false;$('status').textContent=id==='paper'?'Compiling PDF…':'Preparing preview…';
  guide();resize();pagination();
  try {
    const [art,w,ownCss]=await Promise.all([state.look==='simple'?null:pictures(state.palette,dynasty+state.look,id),id==='paper'?null:getFrame(id),usesOwn()?cached('assets/own/styles.css',r=>r.text()):'']);
    if(revision!==current)return;
    if(w)paintFrame(w,p,art,dynasty,ownCss);else await compile(p,art,dynasty,current);
    if(current===revision){$('status').hidden=true;$('pager').inert=false;pagination()}
  }catch(e){if(revision===current)error(e)}
}
function error(e){console.error(e);$('status').hidden=false;$('status').textContent='Preview unavailable. '+e.message+' You can still download the starter files below.'}
let worker,renderer;
async function compile(p,art,dynasty,current){
  if(!worker){
    worker=new Worker('compile.js',{type:'module'});
    renderer=import('./assets/vendor/pdf.min.mjs');
    worker.onmessage=({data})=>{if(job?.id===data.id) data.error?job.reject(Error(data.error)):job.resolve(data.bytes)};
    worker.onerror=()=>job?.reject(Error('Could not start the PDF compiler.'));
  }
  job?.resolve(null);
  const data=await new Promise((resolveJob,reject)=>{
    job={id:current,resolve:resolveJob,reject};
    worker.postMessage({id:current,p,art,dynasty,cover:state.cover,fonts:fontKeys.map(resolve).map(k=>[k,family(k)])});
  });
  if(!data || revision!==current)return;
  const pdfjs=await renderer;
  pdfjs.GlobalWorkerOptions.workerSrc=new URL('assets/vendor/pdf.worker.min.mjs',location.href).href;
  const url=URL.createObjectURL(new Blob([data],{type:'application/pdf'}));
  const doc=await pdfjs.getDocument({data, useWasm:false}).promise;
  if(revision!==current){URL.revokeObjectURL(url);doc.destroy();return}
  URL.revokeObjectURL($('pdfLink').href);$('pdfLink').href=url;$('pdfLink').hidden=false;
  pdf?.destroy();pdf=doc;pages=doc.numPages;page=1;
  await showPage(current);
}
async function showPage(current){
  const n=page,source=await pdf.getPage(n),canvas=document.createElement('canvas');
  const viewport=source.getViewport({scale:2});
  canvas.width=viewport.width;canvas.height=viewport.height;
  await source.render({canvasContext:canvas.getContext('2d'),viewport}).promise;
  canvas.setAttribute('aria-label','PDF page '+n);
  if(current===revision && n===page){$('paper').replaceChildren(canvas);$('paper').scrollTop=0;pagination()}
}
if(location.protocol==='file:')$('local').hidden=false;
else raw('assets/catalog.json').then(r=>r.json()).then(data=>{catalog=data;init()}).catch(error);
