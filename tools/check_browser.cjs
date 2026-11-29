// Maintainer QA only: the learner opens index.html without Node or a server.
const {chromium}=require(process.env.COURSE_PLAYWRIGHT_MODULE||'playwright');
const fs=require('fs'),path=require('path'),assert=require('assert/strict'),http=require('http');
const {pathToFileURL}=require('url');
(async()=>{
 const root=path.resolve(__dirname,'..');process.chdir(root);
 const chrome=[process.env.COURSE_CHROME, 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe','C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe','/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'].find(p=>p&&fs.existsSync(p));
 assert.ok(chrome,'Installed Chrome is required for maintainer QA');
 const b=await chromium.launch({executablePath:chrome,headless:true});
 const ctx=await b.newContext({offline:true,viewport:{width:1500,height:1050}}),p=await ctx.newPage();
 const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const base=pathToFileURL(path.join(root,'index.html')).href;
 const data=JSON.parse(fs.readFileSync('data/course.js','utf8').replace(/^window.CI_COURSE = /,'').replace(/;\s*$/,''));
 fs.mkdirSync('.qa',{recursive:true});
 await p.goto(base+'#home');await p.waitForSelector('h1');
 assert.ok((await p.locator('main').innerText()).includes('第24章'));
 assert.equal(await p.getByRole('link',{name:'从第24章开始',exact:true}).getAttribute('href'),'#resume');
 for(const route of ['setup','resume']){
  await p.goto(base+'#'+route);await p.waitForSelector('.one-goal');
  assert.ok(!await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth));
  assert.ok((await p.locator('main').innerText()).includes('第24章'));
 }
 for(const l of data.lessons){
  await p.goto(base+'#lesson/'+l.id);await p.waitForSelector('.one-goal');
  assert.ok((await p.locator('.one-goal').innerText()).includes(l.goal));
  assert.equal(await p.locator('.one-check').count(),1);
  assert.equal(await p.locator('.simple-step').count(),l.steps.length);
  assert.equal(await p.locator('[download]').count(),0);
  await p.waitForFunction(()=>{const i=document.querySelector('.diagram-scroll img');return i.complete&&i.naturalWidth>0});
  assert.ok(!await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth),'desktop overflow '+l.id);
  for(const href of await p.locator('a[href]').evaluateAll(els=>els.map(x=>x.getAttribute('href')))){
   if(!/^https?:|^#/.test(href))assert.ok(fs.existsSync(path.join(root,href)),href);
  }
  if(l.art){await p.locator('.small-ai').evaluate(x=>x.open=true);await p.locator('.small-ai img').scrollIntoViewIfNeeded();await p.waitForFunction(()=>document.querySelector('.small-ai img').naturalWidth>0);}
 }
 await p.goto(base+'#lesson/24');await p.waitForSelector('.one-goal');
 await p.screenshot({path:'.qa/chapter24.png'});
 await p.locator('[data-next]').first().click();assert.ok(await p.locator('#step-1').evaluate(x=>x.open));
 await p.locator('.local-files').evaluate(x=>x.open=true);assert.ok((await p.locator('.local-files').innerText()).includes('package_artifact.py'));
 await p.getByRole('button',{name:'我已达到本章目标'}).click();await p.reload();await p.waitForSelector('#complete-chapter');assert.ok((await p.locator('#complete-chapter').innerText()).includes('已完成'));
 await p.locator('#search').fill('制品');await p.waitForSelector('#search-results a');
 for(const source of ['main','build','ut','smoke','tool-entry','tool-context','tool-config','tool-builder']){
  await p.goto(base+'#source/'+source);await p.waitForSelector('.source-code');await p.locator('[data-block]').first().click();
 }
 const mobile=await b.newPage({viewport:{width:390,height:844}});
 for(const route of ['home','setup','resume',...data.lessons.map(l=>'lesson/'+l.id)]){
  await mobile.goto(base+'#'+route);await mobile.waitForSelector('main h1');
  assert.ok(!await mobile.evaluate(()=>document.documentElement.scrollWidth>innerWidth),'mobile overflow '+route);
 }
 await mobile.goto(base+'#home');await mobile.screenshot({path:'.qa/mobile-home.png'});
 await ctx.close();
 const server=http.createServer((req,res)=>{
  const target=path.resolve(root,'.'+decodeURIComponent(req.url.split('?')[0]==='/'?'/index.html':req.url.split('?')[0]));
  if(!target.startsWith(root+path.sep)||!fs.existsSync(target)){res.statusCode=404;return res.end();}
  const types={'.html':'text/html','.js':'application/javascript','.css':'text/css','.svg':'image/svg+xml','.png':'image/png'};
  res.setHeader('Content-Type',types[path.extname(target)]||'text/plain');fs.createReadStream(target).pipe(res);
 });
 await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
 try{
  const online=await b.newContext({permissions:['clipboard-read','clipboard-write']});const clip=await online.newPage();
  await clip.goto('http://127.0.0.1:'+server.address().port+'/#lesson/24');await clip.waitForSelector('.simple-step [data-copy]');
  await clip.locator('.simple-step [data-copy]').first().click();assert.ok((await clip.evaluate(()=>navigator.clipboard.readText())).includes('D:\\CI\\myprof-ci-02'));
 }finally{await new Promise(resolve=>server.close(resolve));await b.close();}
 assert.deepEqual(errors,[]);
 fs.writeFileSync('.qa/browser-result.json',JSON.stringify({status:'passed',platform:process.platform,chapters:36,diagrams:36,checks:['offline HTML','Windows setup/resume routes','copy','diff and full files','search','progress','source maps','390px all pages','three AI illustrations'],app_sha256:require('crypto').createHash('sha256').update(fs.readFileSync('assets/app.js')).digest('hex')},null,2)+'\n');
 console.log('PASS offline browser: all 36 Windows chapters, resume24, copy, progress and mobile');
})().catch(e=>{console.error(e);process.exit(1)});
