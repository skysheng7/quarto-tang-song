// Optional README screenshots. Run with playwright and Chromium installed.
// Serve docs at localhost:8000 before running this script.
const { chromium } = require('playwright')
const base = process.argv[2] || 'http://127.0.0.1:8000/'
async function run() {
  const browser = await chromium.launch()
  try {
    const page = await browser.newPage({viewport:{width:1120,height:820},deviceScaleFactor:1.5})
    await page.goto(base+'palettes.html')
    await page.addStyleTag({content:`
      @font-face{font-family:Book;src:url(assets/fonts/eb-garamond.ttf)}
      body {background:#faf8f2; padding:0}
      #sheet{display:grid;grid-template-columns:repeat(2,1fr);padding:14px;gap:14px}
      #sheet.pairings{display:flex;flex-wrap:wrap;justify-content:center}
      .pairings figure{width:calc(50% - 7px)}
      #sheet.pairings h2{width:100%;font-size:36px}
      figure{margin:0;overflow:hidden}
      .scene{aspect-ratio:16/9;background-size:100% 100%;padding:0 6.8%;display:flex;flex-direction:column;justify-content:center;align-items:flex-start}
      .scene strong{font:normal 37px/1.2 'Kaiti SC',STKaiti,serif;letter-spacing:.065em}
      .scene span{font:26px/1.2 Book,serif;margin-top:8px;max-width:55%;text-wrap:balance}
      figcaption{display:flex;align-items:center;justify-content:space-between;padding:12px 3px 6px;color:#362e27;font:17px ui-monospace,monospace}
      .swatch{display:flex;overflow:hidden;border-radius:3px;width:39%;height:16px}
      .swatch i{flex:1}
      #sheet h2{margin:8px 0 0;font:31px Book;color:#7e2525;text-align:center}
    `})
    for(const [name,items] of Object.entries({
      artwork:[
        ['cui-jin-tuan-hua','3d'],['sheng-tang-jun-ma','2d'],
        ['chang-an-ye-yan','3d'],['fei-lian-xian-rui','2d'],
        ['jiang-tian-die-zhang','3d'],['jiang-xue-chu-rong','2d'],
        ['he-li-qing-xiao','2d'],['lian-pu-wen-ying','3d']
      ],
      pairings:[
        ['cui-jin-tuan-hua','3d'],['chang-an-ye-yan','3d'],
        ['jin-an-ta-yue','3d'],['zi-teng-xing-yu','2d'],
        ['pi-pa-ye-yu','2d'],['xi-shan-wan-cui','3d']
      ],
      depth:['chang-an-ye-yan','cui-jin-tuan-hua','lian-pu-wen-ying'].flatMap(id=>[[id,'2d'],[id,'3d']])
    })){
      await page.evaluate(async ({items,name})=>{
        watcher.disconnect()
        const themes=(await (await fetch('assets/catalog.json')).json()).palettes
        const sheet=document.createElement('div')
        sheet.id='sheet'
        if(name==='depth')sheet.innerHTML='<h2>2D · Painting</h2><h2>3D · Paper relief</h2>'
        sheet.className=name
        let dynasty
        const pending=[]
        for(const [id,style] of items){
          const p=themes[id],card=cards.find(c=>c.querySelector('button').value===id)
          if(name==='pairings' && dynasty!==p.dynasty){
            dynasty=p.dynasty
            const heading=document.createElement('h2')
            heading.textContent={tang:'唐 · Tang',song:'宋 · Song'}[dynasty]
            sheet.append(heading)
          }
          look=style;paint(card)
          const bg=card.querySelector('.title').style.backgroundImage
          const fig=document.createElement('figure')
          fig.innerHTML='<div class="scene"><strong>'+p.name_zh+'</strong><span>'+p.name_en+'</span></div>'
          if(name==='pairings')fig.innerHTML+='<figcaption>'+id+'<div class="swatch">'+p.colors.map(c=>'<i style="background:'+c+'"></i>').join('')+'</div></figcaption>'
          Object.assign(fig.firstChild.style,{backgroundImage:bg,color:p.roles['title-text']})
          sheet.append(fig)
          const img=new Image()
          img.src=bg.slice(5,-2)
          pending.push(img.decode())
        }
        document.body.replaceChildren(sheet)
        await Promise.all(pending)
        await document.fonts.ready
      },{items,name})
      await page.locator('#sheet').screenshot({path:'docs/'+name+'.png'})
    }
    await page.addStyleTag({content:`
      #chart{padding:6px 26px 32px;color:#32291f}
      #chart section{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:18px}
      #chart h2{margin:24px 0 14px;font:32px Book,serif;color:#862e23}
      #chart b{font:21px 'Kaiti SC',STKaiti,serif}
      #chart code{font:13px ui-monospace,monospace;margin-left:8px}
      #chart .swatch{margin-top:6px;width:100%;height:32px}
    `})
    await page.evaluate(async ()=>{
      const themes=(await (await fetch('assets/catalog.json')).json()).palettes
      const chart=document.createElement('main')
      chart.id='chart'
      for(const dynasty of ['Tang','Song','General']){
        const group=Object.entries(themes).filter(([,p])=>p.dynasty===dynasty.toLowerCase())
        const title=document.createElement('h2')
        title.textContent=dynasty+' ('+group.length+')'
        const grid=document.createElement('section')
        chart.append(title,grid)
        for(const [id,p] of group){
          const entry=document.createElement('div')
          entry.innerHTML='<b>'+p.name_zh+'</b><code>'+id+'</code><div class="swatch">'+p.colors.map(c=>'<i style="background:'+c+'"></i>').join('')+'</div>'
          grid.append(entry)
        }
      }
      document.body.replaceChildren(chart)
      await document.fonts.ready
      for(const entry of chart.querySelectorAll('section > div')){
        if(entry.scrollWidth>entry.clientWidth || entry.clientHeight>75)throw Error(entry.textContent)
      }
    })
    await page.locator('#chart').screenshot({path:'palettes/palettes_preview.png'})
    await page.goto(base+'fonts.html')
    await page.addStyleTag({content:`
      body{padding:0;background:#faf8f2}
      #sheet{display:grid;grid-template-columns:1fr 1fr;padding:26px 32px 12px;gap:42px}
      h2{margin:0 0 12px;color:#842b2a;font:32px 'show-eb-garamond',serif}
      article{display:flex;align-items:center;justify-content:space-between;padding:12px 0;gap:12px;border:none;border-top:1px solid #dfd7c6;border-radius:0;background:none;height:70px}
      article b{font-size:29px;white-space:nowrap;color:#233b34}
      article code{font:16px ui-monospace,monospace;color:#685b4e}
    `})
    await page.evaluate(async ()=>{
      const sheet=document.createElement('div');sheet.id='sheet'
      for(const [i,group] of [...document.querySelectorAll('.cards')].entries()){
        const column=document.createElement('div')
        column.innerHTML='<h2>'+(i?'English':'Chinese')+'</h2>'
        for(const card of group.querySelectorAll('article')){
          const name=card.querySelector('button').textContent
          const sample=card.querySelector('b')
          sample.style.fontFamily=card.querySelector('div').style.fontFamily
          const label=document.createElement('code');label.textContent=name
          card.replaceChildren(sample,label);column.append(card)
        }
        sheet.append(column)
      }
      document.body.replaceChildren(sheet)
      await document.fonts.ready
    })
    await page.locator('#sheet').screenshot({path:'docs/typefaces.png'})
  } finally {await browser.close()}
}
run().catch(e=>{ console.error(e);process.exitCode=1 })
