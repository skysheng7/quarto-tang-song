// This worker is loaded only for PDF previews. All files stay on the same origin.
import init,{TypstCompilerBuilder} from './assets/vendor/typst_ts_web_compiler.mjs';
const get=async path=>{
  const response=await fetch('assets/'+path);
  if(!response.ok)throw Error('Missing '+path);
  return response;
};
async function start(){
  const wasm=(await get('vendor/compiler.gz')).body.pipeThrough(new DecompressionStream('gzip'));
  await init({module_or_path:await new Response(wasm).arrayBuffer()});
  return (await get('article.typ')).text();
}
const ready=start();
let instance,signature;
function drawings(art,cover,song){
  const values={};
  for(const [part,data] of Object.entries(art)) {
    const name=part==='title'?'banner':part;
    let svg=data;
    if(name==='banner'){
      if(cover){
        const direction=song?'y1="1" y2=".78"':'y1="0" y2=".22"';
        const color=svg.match(/stop-color="(#[0-9a-f]+)"/i)[1];
        svg=svg.replace('</svg>',`<defs><linearGradient id="paper" x2="0" ${direction}><stop stop-color="${color}"/><stop offset="1" stop-color="${color}" stop-opacity="0"/></linearGradient></defs><rect width="1600" height="900" fill="url(#paper)"/></svg>`);
      }else{
        svg=svg.replace('viewBox="0 0 1600 900" width="1600"','viewBox="-1325 0 2925 900" width="2925"')
          .replace('x="0" width="1600"','x="-1325" width="2925"').replace('stop-opacity=".52"','stop-opacity="1"');
      }
    }
    const [,width,height]=svg.match(/viewBox="[^"]+" width="(\d+)" height="(\d+)"/);
    instance.add_source('/'+name+'.svg',svg);
    values[name]='read("/'+name+'.svg")';
    values[name+'-shape']=Number(width)/Number(height);
  }
  return '('+Object.entries(values).map(([k,v])=>k+':'+v).join(',')+',corner-width:'+(song?'2.1':'1.1')+',cover-top:'+song+')';
}
async function compile({fonts,art,cover,dynasty,p}){
  const template=await ready;
  const wanted=[...new Set(fonts.map(([id])=>id))].sort();
  if(signature!==wanted.join()){
    const builder=new TypstCompilerBuilder();
    builder.set_dummy_access_model();
    for(const id of wanted)await builder.add_raw_font(new Uint8Array(await (await get('fonts/'+id+'.ttf')).arrayBuffer()));
    instance?.free();instance=await builder.build();signature=wanted.join();
  }
  instance.reset();
  const colors=Object.entries(p.roles).map(([key,c])=>key+':rgb("'+c+'")').join(',');
  const bands=p.colors.filter(c=>c!==p.roles['title-bg']).map(c=>'rgb("'+c+'"),').join('');
  const song=dynasty==='song';
  const picture=art?drawings(art,cover,song):'none';
  const source=template+`
#let settings = (
 colors:(${colors}), bands:(${bands}), art:${picture},
 heading-font:("${fonts[1][1]}","${fonts[0][1]}"), body-font:("${fonts[3][1]}","${fonts[2][1]}"),
 seal:("大","${song?'宋':'唐'}"), seal-bg:rgb("${p.art['seal-bg']}"),seal-text:rgb("${p.art['seal-text']}")
)
#show: doc => tang-article(theme:settings,title:[Colors of Chang’an],subtitle:[长安设色],
 authors:((name:[An illustrated guide · 唐宋],affiliation:[]),),cover:${cover},doc)
= Mineral pigments 青绿

Azurite and malachite give the hills their blue and green.

石青与石绿是青绿山水画的主要颜色。

#quote(block:true)[Follow the color from the roof tiles to the distant hills.]

= Ink and paper 水墨

An unpainted passage can suggest water, a bank of mist or the space between two mountains.
`;
  instance.add_source('/main.typ',source);
  const result=instance.compile('/main.typ',[],'pdf',1);
  if(!result.result)throw Error(JSON.stringify(result.diagnostics || result).slice(0,300));
  return result.result;
}
let queue=Promise.resolve();
self.onmessage=({data})=>{
  queue=queue.then(async()=>{
    try{const bytes=await compile(data);postMessage({id:data.id,bytes},[bytes.buffer])}
    catch(e){postMessage({id:data.id,error:String(e)})}
  });
};
