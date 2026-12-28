const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();
for(const [h,n,w,ht] of [['5070','aarets-frugt-og-baer_50x70cm',500,700],['A','aarets-frugt-og-baer_A2',420,594],['A','aarets-frugt-og-baer_A3',297,420]]){
 const p=await b.newPage({viewport:{width:1415,height:h=='A'?2001:1981},deviceScaleFactor:n.endsWith('A3')?1:2});
 await p.goto('file://'+__dirname+'/out/'+h+'.html');await p.evaluate(()=>document.fonts.ready);
 if(!n.endsWith('A3'))await p.screenshot({path:'out/'+n+'.png'});
 await p.pdf({path:'out/'+n+'.pdf',width:w+'mm',height:ht+'mm',printBackground:true,pageRanges:'1'});await p.close()}
await b.close()})()
