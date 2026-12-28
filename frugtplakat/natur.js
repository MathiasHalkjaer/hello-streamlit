const {chromium}=require('playwright'),d=__dirname+'/out/';(async()=>{const b=await chromium.launch();
const p=await b.newPage({viewport:{width:1500,height:2100},deviceScaleFactor:2});await p.goto('file://'+d+'natur.html');await p.evaluate(()=>document.fonts.ready);
await p.screenshot({path:d+'naturlig-stoerrelse_50x70cm.png'});
await p.pdf({path:d+'naturlig-stoerrelse_50x70cm.pdf',width:'500mm',height:'700mm',printBackground:true,pageRanges:'1'});await p.goto('file://'+d+'natur-bleed.html');await p.evaluate(()=>document.fonts.ready);await p.pdf({path:d+'naturlig-stoerrelse_50x70cm_3mm-bleed.pdf',width:'506mm',height:'706mm',printBackground:true,pageRanges:'1'});await b.close()})()
