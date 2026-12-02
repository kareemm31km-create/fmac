const { chromium } = require('playwright'); const path=require('path');
(async()=>{ const b=await chromium.launch(); const d=path.resolve(__dirname,'..');
 let p=await b.newPage({viewport:{width:2400,height:1200}}); await p.goto('file://'+d+'/src/storyboard.html'); await p.evaluate(()=>document.fonts.ready);
 await p.screenshot({path:d+'/storyboard.png',fullPage:true});
 p=await b.newPage({viewport:{width:1080,height:1920}}); await p.goto('file://'+d+'/src/cover.html'); await p.evaluate(()=>document.fonts.ready);
 await p.screenshot({path:d+'/cover.png'}); await b.close(); })();
