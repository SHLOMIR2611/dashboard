// בניית docs/guide.pdf מתוך docs/guide/guide.html:  node docs/guide/build.js
// שתי הרצות: הראשונה מוצאת באיזה עמוד מתחיל כל פרק, השנייה ממלאת את תוכן העניינים.
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),{execFileSync}=require('child_process');
const D=__dirname,OUT=path.join(D,'..','guide.pdf'),TMP=path.join(D,'.tmp.html');
const EDITION='A249 · 01/01/2027';
(async()=>{
  const src=fs.readFileSync(path.join(D,'guide.html'),'utf8'),T=[...src.matchAll(/data-t="([^"]+)"/g)].map(m=>m[1]);
  const b=await chromium.launch(),p=await b.newPage();
  const make=async(pages,marks)=>{
    let i=0,h=src.replace(/(<section class="ch[^>]*data-t="([^"]+)")>/g,(a,x,t)=>{i++;return x+` id="c${i}">${marks?`<span class="mk">QQ${i}QQ</span>`:''}<h1>${i}. ${t}</h1>`;});
    h=h.replace('{{TOC}}',T.map((t,k)=>`<a href="#c${k+1}"><span>${k+1}. ${t}</span><b>${pages[k]||0}</b></a>`).join(''));
    fs.writeFileSync(TMP,h);await p.goto('file://'+TMP);await p.evaluate(()=>document.fonts.ready);
    await p.pdf({path:OUT,preferCSSPageSize:true,printBackground:true,displayHeaderFooter:true,headerTemplate:'<span></span>',
      footerTemplate:`<div dir="rtl" style="width:100%;text-align:center;font-size:7.5pt;color:#7a7068;font-family:Liberation Sans,Arial">מדריך למשתמש · דאשBורד מרכז בקרה בטיחות גהות · ${EDITION} · עמוד <span class="pageNumber"></span> מתוך <span class="totalPages"></span></div>`});
  };
  await make([],true);
  const pg=execFileSync('pdftotext',[OUT,'-'],{maxBuffer:1e8}).toString().split('\f');
  const pages=T.map((_,k)=>pg.findIndex(t=>t.includes(`QQ${k+1}QQ`))+1);
  await make(pages,false);await b.close();fs.unlinkSync(TMP);console.log('עמודי הפרקים:',pages.join(','));
})().catch(e=>{console.error(e);process.exit(1)});
