// Renders the logo + Android launcher icons with Playwright (fonts from ./fonts when present).
const {chromium}=require('playwright');
const path=require('path'),fs=require('fs');
const ROOT=path.resolve(__dirname,'..','..');
const url=v=>'file://'+path.join(__dirname,'logo.html')+'?v='+v;
async function shot(b,v,w,h,out,scale){
  fs.mkdirSync(path.dirname(out),{recursive:true});
  const ctx=await b.newContext({viewport:{width:w,height:h},deviceScaleFactor:scale});
  const p=await ctx.newPage();await p.goto(url(v));
  await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);
  await p.screenshot({path:out,omitBackground:true});await ctx.close();
}
(async()=>{
  const b=await chromium.launch();
  const A=path.join(ROOT,'assets','logo');
  await shot(b,'lockup',1024,1180,path.join(A,'durood-e-aarifeen-logo.png'),1);
  await shot(b,'badge',1024,1024,path.join(A,'durood-e-aarifeen-badge.png'),1);
  await shot(b,'icon',1024,1024,path.join(A,'app-icon-1024.png'),1);
  await shot(b,'lockup',1024,1180,path.join(ROOT,'www','logo.png'),0.5);
  const dens={mdpi:[48,108],hdpi:[72,162],xhdpi:[96,216],xxhdpi:[144,324],xxxhdpi:[192,432]};
  for(const [d,[l,f]] of Object.entries(dens)){
    const R=path.join(ROOT,'resources','android','mipmap-'+d);
    await shot(b,'icon',1024,1024,path.join(R,'ic_launcher.png'),l/1024);
    await shot(b,'round',1024,1024,path.join(R,'ic_launcher_round.png'),l/1024);
    await shot(b,'fg',1024,1024,path.join(R,'ic_launcher_foreground.png'),f/1024);
  }
  await b.close();console.log('logo done');
})();
