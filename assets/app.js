'use strict';
(() => {
  const course=window.CI_COURSE, lessons=course.lessons, reference=window.CI_REFERENCE;
  const $=(selector,root=document)=>root.querySelector(selector);
  const main=$('#main-content');
  const escape=value=>String(value??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const pad=n=>String(n).padStart(2,'0');
  const progressKey='ci-course-windows-v1';
  let completed=[];try{completed=JSON.parse(localStorage.getItem(progressKey)||'[]').filter(n=>Number.isInteger(n)&&n>0&&n<=lessons.length);}catch(_){}
  let currentId=1, copyCounter=0;const copies=new Map();let toastTimer;
  function toast(message){$('#toast').textContent=message;$('#toast').classList.add('visible');clearTimeout(toastTimer);toastTimer=setTimeout(()=>$('#toast').classList.remove('visible'),2200);}
  function syntax(line){let value=escape(line);if(/^\s*#/.test(line))return `<span class="tok-comment">${value}</span>`;return value.replace(/^(\s*-?\s*)([A-Za-z_][\w.-]*)(:)/,'$1<span class="tok-key">$2</span>$3');}
  function code(text,label='在终端执行'){
    const key='copy-'+(++copyCounter);copies.set(key,text);
    return `<div class="code-shell"><div class="code-top"><span>${escape(label)}</span><button class="copy-button" data-copy="${key}">复制</button></div><pre><code>${text.replace(/\n$/,'').split('\n').map((line,i)=>`<span class="code-line"><span class="line-no" aria-hidden="true">${i+1}</span>${syntax(line)||' '}</span>`).join('')}</code></pre></div>`;
  }
  function nav(){
    const total=lessons.length;$('#progress').max=total;$('#progress').value=completed.length;$('#progress-label').textContent=completed.length+' / '+total;
    const activeGroup=course.groups.find(g=>currentId>=g.start&&currentId<=g.end);
    $('#chapter-nav').innerHTML=course.groups.map(g=>`<details class="nav-group" ${g===activeGroup?'open':''}><summary>${escape(g.title)}</summary>${lessons.filter(x=>x.id>=g.start&&x.id<=g.end).map(x=>`<a href="#lesson/${x.id}" class="chapter-link ${x.id===currentId?'active':''} ${completed.includes(x.id)?'done':''}" data-chapter="${x.id}"><span class="chapter-num"><span>${pad(x.id)}</span></span><span>${escape(x.title)}</span></a>`).join('')}</details>`).join('');
  }
  function home(){
    $('#breadcrumb').textContent='Windows · 从第24章继续';
    main.innerHTML=`<section class="simple-home"><div class="eyebrow">Windows / PowerShell · 本地运行 + GitHub CI</div><h1>从第24章，<br>接着动手。</h1><p class="lede">前23章的Git历史留在原练习库。先在Windows把已有测试与编译接起来，第24章才亲手学习打包。</p><div class="home-actions"><a class="button primary" href="#resume">从第24章开始</a><a class="button" href="#setup">准备Windows环境</a><a class="button" href="#lesson/1">查看全部36章</a></div></section><section class="panel"><h2>两份目录，职责清楚</h2><p>教材：<code>D:\\CI\\msprof-ci-course-windows</code>，双击<code>index.html</code>即可离线阅读。</p><p>练习：<code>D:\\CI\\myprof-ci-02</code>，克隆已有的<a href="https://github.com/Orion-code22/myprof-ci-02" target="_blank" rel="noreferrer">myprof-ci-02</a>，以后继续在这里提交PR。</p><p>本机命令全部是PowerShell；YAML的run仍在远端Linux执行。Windows的.exe与Linux产物分别打包、分别测试。</p></section><section class="panel"><h2>第一次在公司电脑打开</h2><ol><li>教材仓库点Code → Download ZIP，解压并改名为msprof-ci-course-windows，放进D:\\CI。</li><li>把根目录<a href="WINDOWS_SETUP_FOR_CODEX.md">WINDOWS_SETUP_FOR_CODEX.md</a>交给Codex，先检测、补安装，再验收。</li><li>完成<a href="#resume">换电脑接续</a>，然后进入<a href="#lesson/24">第24章</a>。</li></ol><p>Python、Git、C++工具准备好就能继续。Docker只在复习第21、22章时需要。</p></section><h2>后面的学习路线</h2><ol class="first-round">${lessons.slice(23).map(x=>`<li><a href="#lesson/${x.id}">第${pad(x.id)}章：${escape(x.title)}</a></li>`).join('')}</ol><p class="small">全部36章和图片都随仓库提供。黄色与咖色界面保留；原Mac版文件保持不变。</p>`;
  }
  function windowsPage(key){
    const page=window.CI_WINDOWS[key];$('#breadcrumb').textContent=page.title;
    main.innerHTML=`<header class="small-chapter-header"><div class="eyebrow">Windows接续 · ${key==='setup'?'先检测环境':'只接上前23章'}</div><h1>${escape(page.title)}</h1><p class="one-goal"><strong>本页目标：</strong>${escape(page.goal)}</p><div class="state-pair"><p><strong>开始前</strong>${escape(page.before)}</p><p><strong>完成后</strong>${escape(page.after)}</p></div></header><section class="small-lesson-explanation">${page.points.map((p,i)=>`<section class="small-concept"><h3>${i+1}. ${escape(p.title)}</h3><p>${escape(p.text)}</p></section>`).join('')}</section>${key==='resume'?'<p class="panel">尚未安装工具？先完成<a href="#setup">Windows环境准备</a>。此页不替你完成第24章打包。</p>':''}<section class="single-experiment"><h2>按顺序做</h2>${page.steps.map((x,i)=>stepHtml(x,i,page.steps.length)).join('')}</section><section class="panel"><h2>本页验收</h2><p>${escape(page.check)}</p><a class="button primary" href="${key==='setup'?'#resume':'#lesson/24'}">${key==='setup'?'换电脑后继续':'进入第24章：亲手打包'}</a></section>`;
  }
  function fileDetails(lesson){
    if(!lesson.changed.length)return '';
    const previous=lessons[lesson.id-2]?.files||{};
    return `<details class="local-files"><summary>可选：查看本章文件与新增内容</summary><p>Copy-Item只复制这些文件，其他已有模块继续保留。YAML中的run在云端Linux执行。</p>${lesson.changed.map(name=>`<details><summary>${escape(name)}</summary><p><code>${escape(lesson.folder+'\\'+name.replaceAll('/','\\'))}</code></p>${code(lineDiff(previous[name]||'',lesson.files[name]),'相对上一章的增量 · +新增 / -删除')}${code(lesson.files[name],name.endsWith('.yml')?'完整文件 · 云端Linux workflow':'完整文件 · 本地与云端共用')}</details>`).join('')}</details>`;
  }
  function lineDiff(before,after){
    const a=before.trimEnd().split('\n'),b=after.trimEnd().split('\n');
    if(!before)return b.map(x=>'+ '+x).join('\n');
    const dp=Array.from({length:a.length+1},()=>new Uint16Array(b.length+1));
    for(let i=a.length-1;i>=0;i--)for(let j=b.length-1;j>=0;j--)dp[i][j]=a[i]===b[j]?1+dp[i+1][j+1]:Math.max(dp[i+1][j],dp[i][j+1]);
    let i=0,j=0,out=[];while(i<a.length||j<b.length){if(i<a.length&&j<b.length&&a[i]===b[j]){out.push('  '+a[i++]);j++;}else if(j<b.length&&(i===a.length||dp[i][j+1]>=dp[i+1][j]))out.push('+ '+b[j++]);else out.push('- '+a[i++]);}
    return out.join('\n');
  }
  function stepHtml(step,index,total){
    const label=step.kind==='terminal'?(step.shell_hint||'本机 PowerShell'):step.kind==='source'?'在原文地图操作':'在GitHub网页操作';
    return `<details class="instruction-step simple-step" id="step-${index}" ${index===0?'open':''}><summary><span class="step-index">${index+1}</span><span><span class="where ${step.kind==='terminal'?'terminal':'website'}">${label}</span><strong>${escape(step.title)}</strong></span></summary><div class="instruction-body">${step.actions?`<ol class="web-actions">${step.actions.map(a=>`<li>${escape(a)}</li>`).join('')}</ol>`:''}${step.url?`<p><a class="button" href="${escape(step.url)}" ${step.kind==='source'?'':'target="_blank" rel="noreferrer"'}>${step.kind==='source'?'打开对应原文':'打开这个页面'}</a></p>`:''}${step.command?code(step.command):''}<section class="step-expected"><strong>执行后应看到</strong><p>${escape(step.expected)}</p>${step.output?`<div class="sample-output"><span>输出示意，编号和耗时以你的实际值为准</span><pre>${escape(step.output)}</pre></div>`:''}</section>${step.error?`<details class="step-help"><summary>结果不一样时再看</summary><p>${escape(step.error)}</p></details>`:''}${index<total-1?`<button class="button next-operation" data-next="${index+1}">核对结果，继续下一步</button>`:'<p class="small">本章操作到这里结束，核对下面的唯一验收。</p>'}</div></details>`;
  }
  function chapter(id){
    const lesson=lessons[id-1];if(!lesson)return missing();currentId=id;nav();$('#breadcrumb').textContent='第'+pad(id)+'章 / '+lesson.title;
    const art=lesson.art?{ 'runner-workspace':['代码与解释器分别准备','纸张比喻源码，工具盒比喻解释器。两者都就绪后才运行程序。图中的20是预期结果示意。'],'image-and-container':['镜像与容器的区别','左边工具箱比喻镜像，右边透明区域比喻独立启动的容器实例。容器共享宿主内核。'],'artifact-handoff':['包怎样交给下游','左边工作台打包，右边工作台只取得包内文件；它们不共享整个工作目录。']}[lesson.art]:null;
    main.innerHTML=`<header class="small-chapter-header"><div class="eyebrow">第${pad(id)}章 / ${lessons.length}</div><h1>${escape(lesson.title)}</h1><p class="one-goal"><strong>本章只完成：</strong>${escape(lesson.goal)}</p><div class="state-pair"><p><strong>开始前</strong>${escape(lesson.before)}</p><p><strong>完成后</strong>${escape(lesson.after)}</p></div></header><section class="small-lesson-explanation"><h2>先理解这${lesson.points.length}点</h2><p>${escape(lesson.why)}</p>${lesson.points.map((p,i)=>`<section class="small-concept"><h3>${i+1}. ${escape(p.title)}</h3><p>${escape(p.text)}</p></section>`).join('')}</section><figure class="small-concept-diagram"><div class="diagram-scroll" tabindex="0" aria-label="本章知识图，可横向滚动"><img src="${lesson.diagram}" alt="${escape(lesson.goal)}"></div>${art?`<details class="small-ai"><summary>用图理解：${escape(art[0])}</summary><img src="assets/illustrations/${lesson.art}.png" alt="${escape(art[1])}" loading="lazy"><p>${escape(art[1])}</p><p class="small">AI生成的概念类比图。</p></details>`:''}</figure><p class="platform-note">本机：Windows PowerShell；YAML中的run：云端Linux。首次换电脑请先完成<a href="#resume">接续检查</a>。</p><section class="single-experiment"><h2>按顺序做</h2>${lesson.steps.map((s,i)=>stepHtml(s,i,lesson.steps.length)).join('')}</section><section class="panel one-check"><h2>本章只验收这一件事</h2><p>${escape(lesson.check)}</p>${lesson.finish?`<p class="finish-reminder">${escape(lesson.finish)}</p>`:''}<button class="button ${completed.includes(id)?'complete':'primary'}" id="complete-chapter">${completed.includes(id)?'✓ 本章已完成':'我已达到本章目标'}</button></section><details class="small-self-check"><summary>想一想：${escape(lesson.question)}</summary><p>${escape(lesson.answer)}</p></details>${fileDetails(lesson)}<div class="chapter-bottom"><a class="button" href="${id===1?'#home':'#lesson/'+(id-1)}">${id===1?'回到首页':'上一章'}</a>${id<lessons.length?`<a class="button primary" href="#lesson/${id+1}">下一章：${escape(lessons[id].title)}</a>`:'<a class="button" href="#source/main">回到msprof原文</a>'}</div>`;
  }
  function sourcePage(key='main',blockId='1',scroll=false) {
    const source=reference.sources.find(s=>s.key===key);
    if(!source)return missing();
    const block=source.blocks.find(b=>b.id===blockId)||source.blocks[0];
    $('#breadcrumb').textContent='原文地图 / '+source.title;
    main.innerHTML=`<div class="eyebrow">Read the real pipeline</div><h1>原文地图</h1><p class="lede">沿着真实行号，逐块追踪作用、输入、输出和依赖。先读配置事实，再看外部服务与运行证据。</p><div class="source-tabs">${reference.sources.map(s=>`<a class="${s.key===key?'active':''}" href="#source/${s.key}">${escape(s.title)}</a>`).join('')}</div><div class="block-list" aria-label="源码区块">${source.blocks.map(b=>`<button class="${b.id===block.id?'active':''}" data-block="${b.id}" data-source="${key}">${b.start}–${b.end} ${b.title}</button>`).join('')}</div><div class="source-grid"><div class="source-code"><pre aria-label="带行号的源码"><code>${source.text.replace(/\n$/,'').split('\n').map((line,i)=>`<span class="code-line ${i+1>=block.start&&i+1<=block.end?'selected':''}" data-source-line="${i+1}" data-source="${key}" id="source-line-${i+1}"><span class="line-no" aria-hidden="true">${i+1}</span>${syntax(line)||' '}</span>`).join('')}</code></pre></div><aside class="source-aside"><section class="panel"><div class="eyebrow">Lines ${block.start}–${block.end}</div><h3>${block.title}</h3><p>${block.explanation}</p><h4>数据和依赖</h4><p class="small">${escape(block.flow)}</p><h4>核对边界</h4><p class="small">${block.status}</p><h4>回到实验</h4><div class="tag-links">${block.lessons.map(id=>`<a href="#lesson/${id}">第 ${pad(id)} 章</a>`).join('')}</div></section><p class="small evidence-path">来源：${escape(source.path)}<br>仓库基线 c74ccc526c26；外部工具包校验信息见版本页。</p></aside></div>`;
    $('.source-code').addEventListener('click',e=>{const line=e.target.closest('[data-source-line]');if(line){const b=source.blocks.find(b=>Number(line.dataset.sourceLine)>=b.start&&Number(line.dataset.sourceLine)<=b.end);if(b) location.hash=`source/${key}/${b.id}`;}});
    if(scroll) requestAnimationFrame(()=>{
      const line=$('#source-line-'+block.start),container=$('.source-code');
      if(line&&container)container.scrollTop=line.offsetTop-container.offsetTop-12;
    });
  }
  function help(){
    $('#breadcrumb').textContent='需要时再查';
    main.innerHTML=`<h1>只查当前卡住的一步</h1><div class="table-scroll"><table><thead><tr><th>想确认什么</th><th>命令或章节</th></tr></thead><tbody><tr><td>当前在哪个目录</td><td><code>Get-Location</code></td></tr><tr><td>当前在哪个分支</td><td><code>git branch --show-current</code> · 第4章</td></tr><tr><td>哪些文件有改动</td><td><code>git status --short</code> / <code>git diff</code> · 第5章</td></tr><tr><td>最后保存的提交</td><td><code>git log -1 --oneline</code> · 第5章</td></tr><tr><td>PR怎么创建与合并</td><td>第7、8章的网页步骤</td></tr><tr><td>网页合并后本地没变</td><td>第9章同步main</td></tr><tr><td>CI到底哪一步错了</td><td>第11、13章：先打开失败Job和Step</td></tr></tbody></table></div><details class="panel"><summary>学到原文件时，再看GitHub与GitCode差异</summary><div class="table-scroll"><table><thead><tr><th>关注点</th><th>GitCode/AtomGit</th><th>GitHub</th><th>核对内容</th></tr></thead><tbody>${reference.differences.map(row=>`<tr>${row.map(t=>`<td>${escape(t)}</td>`).join('')}</tr>`).join('')}</tbody></table></div></details>`;
  }
  function evidence(){
    $('#breadcrumb').textContent='Windows版 · 实际验证';const check=window.CI_STEP_VALIDATION;
    main.innerHTML=`<h1>验证与来源</h1><p>Windows本地命令与Linux云端配置分开验证。远端实验使用一个教材验证workflow，练习PR由你逐章操作。</p>${check?`<section class="panel"><p>记录：${escape(check.date)}</p><ul>${check.checks.map(x=>`<li>${escape(x)}</li>`).join('')}</ul>${check.run?`<p><a href="${escape(check.run.url)}" target="_blank" rel="noreferrer">打开真实验证运行</a> · ${escape(check.run.conclusion)}</p><p>测试SHA：<code>${escape(check.run.test_sha)}</code></p>`:''}</section>`:'<p class="panel">本版验证正在准备；尚未取得Windows真实运行结果。请以仓库validation/REPORT.md为准。</p>'}<p>公司的软件安装、管理员权限、重启与网络仍需在现场检查；云端Windows通过不等于已经配置好了你的公司电脑。</p><p>原msprof源码基线：<code>c74ccc526c260600183787f59615a4183c7f7cdb</code>，四份原workflow与工具包校验信息保留在sources目录。正式msprof与两卡NPU任务未运行。</p><p>现有Mac教程和练习目录保持不变。原文地图仍可离线查看；下载教材不会自动提交任何PR。</p>`;
  }
  function missing(){main.innerHTML='<h1>没有找到这一页</h1><a href="#home">回到首页</a>';}
  function route(){copies.clear();const parts=location.hash.replace(/^#/,'').split('/');$('#sidebar').classList.remove('open');$('#mobile-scrim').hidden=true;$('#menu-toggle').setAttribute('aria-expanded','false');if(parts[0]==='setup'||parts[0]==='resume')windowsPage(parts[0]);else if(parts[0]==='lesson')chapter(Number(parts[1]));else if(parts[0]==='source')sourcePage(parts[1]||'main',parts[2]||'1',Boolean(parts[2]));else if(parts[0]==='handbook'||parts[0]==='compare')help();else if(parts[0]==='evidence')evidence();else home();window.scrollTo(0,0);}
  async function copyText(key,button){const value=copies.get(key);try{await navigator.clipboard.writeText(value);toast('已复制命令');}catch(_){const box=document.createElement('textarea');box.value=value;box.className='manual-copy';button.closest('.code-shell').appendChild(box);box.focus();box.select();if(document.execCommand('copy')){box.remove();toast('已复制命令');}else toast('已选中文本，请按⌘C / Ctrl+C');}}
  document.addEventListener('click',e=>{
    const copy=e.target.closest('[data-copy]');if(copy){copyText(copy.dataset.copy,copy);return;}
    const next=e.target.closest('[data-next]');if(next){const target=$('#step-'+next.dataset.next);if(target){document.querySelectorAll('.simple-step').forEach(s=>s.open=s===target);target.open=true;target.scrollIntoView({behavior:'smooth',block:'start'});}return;}
    const block=e.target.closest('[data-block]');if(block){location.hash='source/'+block.dataset.source+'/'+block.dataset.block;return;}
    if(e.target.id==='complete-chapter'){if(!completed.includes(currentId))completed.push(currentId);try{localStorage.setItem(progressKey,JSON.stringify(completed));}catch(_){}e.target.textContent='✓ 本章已完成';e.target.className='button complete';nav();}
    if(e.target.closest('#search-results a')){$('#search-results').hidden=true;$('#search').value='';}
  });
  $('#search').addEventListener('input',e=>{const query=e.target.value.trim().toLowerCase();const results=$('#search-results');if(!query){results.hidden=true;return;}const found=lessons.filter(x=>[x.title,x.goal,...x.points.map(p=>p.title+' '+p.text)].join(' ').toLowerCase().includes(query)).slice(0,8);results.innerHTML=found.length?found.map(x=>`<a href="#lesson/${x.id}"><strong>${pad(x.id)} ${escape(x.title)}</strong><small>${escape(x.goal)}</small></a>`).join(''):'<p>换一个词试试，例如分支、合并或制品。</p>';results.hidden=false;});
  document.addEventListener('click',e=>{if(!e.target.closest('.search-wrap'))$('#search-results').hidden=true;});
  document.addEventListener('keydown',e=>{if(e.key==='Escape'){$('#search-results').hidden=true;$('#sidebar').classList.remove('open');$('#mobile-scrim').hidden=true;}if(e.key==='/'&&!/input|textarea|select/i.test(document.activeElement.tagName)){e.preventDefault();$('#search').focus();}});
  $('#menu-toggle').addEventListener('click',()=>{const open=$('#sidebar').classList.toggle('open');$('#mobile-scrim').hidden=!open;$('#menu-toggle').setAttribute('aria-expanded',String(open));});
  $('#mobile-scrim').addEventListener('click',()=>{$('#sidebar').classList.remove('open');$('#mobile-scrim').hidden=true;$('#menu-toggle').setAttribute('aria-expanded','false');});
  window.addEventListener('hashchange',route);nav();route();
})();
