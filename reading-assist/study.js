// In-reader study tools. All dynamic markup comes from bundled course data or validated enums.
const study = (() => {
  const {ids,scenario,solve,profile,clean}=learningCore;
  const {sources,nodes,paths}=studyGraph;
  const choices=['zh','en','id','th','vi'];
  const labels=['中文','English','Bahasa Indonesia','ไทย','Tiếng Việt'];
  const tabs={map:'教材对照',quiz:'双项自测',lab:'条件推演'};
  const strategies={
    start:'先做一道中文题，再用熟悉的语言解一道新题。',
    language:'概念理解较稳。重点对照原文中的中文表达。',
    concept:'中文理解较稳。试着改变条件，重新判断最佳方案。',
    both:'先对照关键词和原文，再用推演检查自己的判断。',
    transfer:'两项表现都较稳。换个情境，试着独立判断。'
  };
  const key='econ.practice.v1';
  let edition=loadLocal('edition','base');
  if (typeof edition!=='string' || !Object.hasOwn(sources,edition)) edition='base';
  let practiceLang=loadLocal('practiceLang',language);
  if (!choices.includes(practiceLang)) practiceLang='en';
  let records=clean(loadLocal(key,[]));
  let tab='map', pid='P03', task, sim, preset;
  let dialog, body, challenge, replay;
  const logo='<svg viewBox="0 0 24 24" aria-hidden="true"><g transform="rotate(-18 12 12)"><circle cx="12" cy="12" r="9"/><ellipse cx="12" cy="12" rx="4.5" ry="9"/><path d="M3 12h18M5 6.5q7 2.5 14 0M5 17.5q7-2.5 14 0"/></g></svg>';
  const selectedAttr=on=>'aria-pressed="'+on+'"';
  const primary=(target,text)=>'<button class="st-primary" data-tab="'+target+'">'+text+' →</button>';

  function createDialog(){
    dialog=document.createElement('dialog');
    dialog.id='st-dialog';
    dialog.setAttribute('aria-labelledby','st-title');
    dialog.innerHTML=`<div class="st-top"><div class="st-name">${logo}<h2 id="st-title">小桌学习室</h2>
      <span>微观经济学 / 机会成本</span></div><button class="round" id="st-close" aria-label="关闭学习室">${icon('close')}</button></div>
      <nav aria-label="学习活动">${Object.entries(tabs).map(([k,title])=>`<button data-tab="${k}">${title}</button>`).join('')}</nav>
      <div class="st-body"></div>`;
    document.body.append(dialog);
    body=dialog.querySelector('.st-body');
    dialog.addEventListener('click',handle);
    dialog.addEventListener('keydown',event=>{
      if(event.key==='Escape') event.stopPropagation();
      if((event.ctrlKey||event.metaKey)&&event.key.toLowerCase()==='k') {
        event.preventDefault(); event.stopPropagation();
      }
    });
    dialog.addEventListener('input',event=>{
      const el=event.target;
      if(!el.dataset.param) return;
      sim[el.dataset.param]=el.type==='range'?el.valueAsNumber:el.checked;
      updateLab();
    });
    dialog.addEventListener('change',e=>{
      if(e.target.id==='st-lang'){
        practiceLang=e.target.value;
        saveLocal('practiceLang',practiceLang);
        draw();
      }
    });
    window.addEventListener('hashchange',()=>dialog.close());
  }

  function open(id, section){
    if(!dialog) createDialog();
    $('mate').querySelector('video')?.pause();
    challenge=null;
    pid=id;
    task=null;
    resetLab(id);
    tab=section;
    draw();
    dialog.showModal();
  }
  function mount(){
    const intro=document.querySelector('#intro .intro-buttons');
    if(!intro || $('st-open'))return;
    const button=document.createElement('button');
    button.id='st-open';
    button.innerHTML=logo+'小桌学习室';
    button.onclick=()=>open('P03','map');
    intro.insertBefore(button,$('resume'));
  }
  function attach(panel,item){
    const tools=document.createElement('div');
    tools.className='st-entry';
    const id=item.id;
    tools.innerHTML=`<button class="st-link">${logo}<span></span> ↗</button>
      <div><button data-open="quiz">双项自测</button><button data-open="lab">条件推演</button></div>`;
    tools.querySelector('.st-link').onclick=()=>open(id,'map');
    tools.querySelectorAll('[data-open]').forEach(b=>b.onclick=()=>open(id,b.dataset.open));
    panel.querySelector('blockquote').after(tools);
    refreshCard();
  }
  function refreshCard(){
    const link=document.querySelector('#responses .st-link span');
    if(!link || !selected || !nodes[selected.id])return;
    link.textContent=edition==='base'?'跨地区教材对照':sources[edition].name+'教材 · '+nodes[selected.id].name;
    const tools=link.closest('.st-entry');
    let hint=tools.querySelector('p');
    if(!hint){hint=document.createElement('p');tools.append(hint);}
    const focus=profile(records).focus;
    const tips={
      start:'',language:practiceBank[selected.id].explain,concept:'先在条件推演中改变一个选项，观察结果。',both:practiceBank[selected.id].explain,
      transfer:'试一试：不看提示，换个情境还能判断吗？'
    };
    hint.textContent=[edition==='base'?'':nodes[selected.id].links[edition],tips[focus]].filter(Boolean).join(' ');
    hint.hidden=!hint.textContent;
  }

  function draw(){
    for(const b of dialog.querySelectorAll('nav button')) b.setAttribute('aria-pressed',String(b.dataset.tab===tab));
    if(tab==='map') showMap();
    if(tab==='quiz') showQuiz();
    if(tab==='lab') showLab();
    body.scrollTop=0;
  }
  function example(book){
    const q=book.challenge;
    if(challenge===null) return `
      <div class="st-kicker">${book.term}</div><h4>${book.title}</h4>
      <p>${book.intro}</p><p class="st-native" lang="${book.lang}">${book.native}</p>
      ${book.url?`<a target="_blank" rel="noopener noreferrer" href="${book.url}">${book.ref} ↗</a>`:`<small>${book.ref}</small>`}`;
    const done=challenge>=0;
    return `<div class="st-kicker">${book.name}案例 · 自编变式 · 不计入自测</div>
      <p>${q.question}</p><div class="st-options st-mini">
      ${q.options.map((v,i)=>`<button data-choice="${i}" ${done?'disabled':''}
        class="${!done?'':q.answer===i?'st-right':challenge===i?'st-wrong':''}">${v} ${!done?'':q.answer===i?'✓':challenge===i?'×':''}</button>`).join('')}</div>
      ${done?`<p role="status">${challenge===q.answer?'答对了。':'再看条件。'}${q.why}</p>`:''}`;
  }
  function showMap(){
    const book=sources[edition], node=nodes[pid];
    const chain=paths[pid].map(k=>`<button data-pid="${k}" ${selectedAttr(k===pid)}>${nodes[k].name}</button>`).join('<span>→</span>');
    body.innerHTML=`<div class="st-line"><div><h3>从熟悉的教材出发</h3>
      <p class="st-note">自选学习经历，可随时切换。案例按原材料改写。</p></div>
      <div class="st-switch">${Object.entries(sources).map(([k,b])=>`<button data-book="${k}" ${selectedAttr(k===edition)}>${b.name}</button>`).join('')}</div></div>
      <div class="st-columns"><section class="st-example">
        ${example(book)}
      </section>
      <section class="st-book"><div class="st-kicker">中国课堂 · ${pid}</div>
        <h4>${node.name}</h4><p>${node.definition}</p>
        <p class="st-connect">${node.links[edition]}</p>
        <button class="st-reference" data-original="${pid}">回看 ${pid} 原文 ↗</button>
      </section></div>
      <div class="st-line st-path"><strong>先修关系</strong><div>${chain}</div></div>
      <div class="st-paras">${ids.map(k=>`<button data-pid="${k}" ${selectedAttr(k===pid)}><small>${k}</small>${nodes[k].name}</button>`).join('')}</div>
      <div class="st-line st-bottom"><button class="st-reference" data-pid="${node.related}">对照 ${node.related} · ${nodes[node.related].name} ↗</button>
       <button class="st-reference" id="st-challenge">${challenge===null?'用'+book.name+'案例练一题':'返回教材案例'}</button>
       ${primary('quiz','双项自测')}</div>`;
  }

  function metric(skill,title){
    const {estimate,count,correct}=profile(records)[skill];
    return `<div class="st-metric"><div class="st-line"><strong>${title}</strong><b>${estimate===null?'待测':estimate+'%'}</b></div>
      <div class="st-track"><i style="width:${estimate??0}%"></i></div><small>答对 ${correct} / ${count} 题</small></div>`;
  }
  function nextQuestion(){
    const done=(id,skill)=>records.some(r=>r.id===id && r.skill===skill);
    const focus=profile(records).focus;
    const priority=focus==='concept'?['concept','language']:['language','concept'];
    // Respect the selected paragraph first, then complete unfinished pairs.
    const order=[pid,...ids.filter(k=>k!==pid)];
    const paired=order.slice(1).filter(id=>done(id,'language')!==done(id,'concept'));
    for(const id of [pid,...paired,...order.slice(1)]) for(const skill of priority){
      if(!done(id,skill)){
        const shuffle=[0,1,2];
        for(let i=2;i>0;i--){
          const j=Math.floor(Math.random()*(i+1));
          [shuffle[i],shuffle[j]]=[shuffle[j],shuffle[i]];
        }
        return {id,skill,shuffle};
      }
    }
    return null;
  }
  function showQuiz(){
    const focus=profile(records).focus;
    task=task||nextQuestion();
    if(task && pid!==task.id){pid=task.id;resetLab(pid);}
    const lang=choices.indexOf(practiceLang);
    let content='';
    if(task){
      const q=practiceBank[task.id], term=task.skill==='language';
      const title=term?'中文理解':'概念迁移';
      const stem=term?`「${q.term}」的意思是？`:q.task[lang];
      const values=term?q.gloss[lang]:q.options.map(n=>n===null?
        ['信息不足','Not enough information','Informasi belum cukup','ข้อมูลไม่เพียงพอ','Không đủ thông tin'][lang]:'¥ '+n);
      const answered=task.pick!==undefined;
      content=`<div class="st-question">
        <div class="st-line"><div class="st-kicker">${task.id} · ${title} &nbsp; ${records.length+(answered?0:1)} / 12</div>
        <div class="lp-field">辅助语言 <select id="st-lang" aria-label="自测辅助语言">${choices.map((k,i)=>`<option value="${k}" ${i===lang?'selected':''}>${labels[i]}</option>`).join('')}</select></div></div>
        <h4>${stem}</h4>
        <div class="st-options" lang="${practiceLang}">${task.shuffle.map((n,i)=>`
          <button data-pick="${n}" ${answered?'disabled':''} class="${answered?(n===0?'st-right':task.pick===n?'st-wrong':''):''}">
          <b>${String.fromCharCode(65+i)}</b> ${values[n]} ${answered && n===0?'✓':answered && n===task.pick?'×':''}</button>`).join('')}</div>
        ${answered?`<p class="st-feedback" role="status"><strong>${task.pick===0?'答对了':'再想一步'} · </strong>${term?q.explain:q.reason}</p>
          <div class="st-line"><button class="st-reference" data-original="${task.id}">回看 ${task.id} 原文 ↗</button>
          ${term?'':'<button class="st-reference" id="st-replay">带入本题条件推演 →</button>'}
          <button class="st-primary" id="st-next">${records.length===12?'查看建议':'下一题'} →</button></div>`:
          '<p class="st-note">每题只记录首次选择。概念题假设其他收益与负担相同。</p>'}
      </div>`;
    }else{
      const missed=[...new Set(records.filter(r=>r.pick!==0).map(r=>r.id))];
      content=`<div class="st-question"><h4>${missed.length?'建议回看这些知识点':'本轮 12 题全部答对'}</h4>
        <div class="st-switch">${missed.map(id=>`<button data-pid="${id}">${id} · ${nodes[id].name}</button>`).join('')}</div>
        ${primary('lab','换一组条件再试')}</div>`;
    }
    let advice=strategies[focus];
    if(focus==='start' && records.length) advice='再完成一道'+(records[0].skill==='language'?'概念迁移':'中文理解')+'题，就能比较两项表现。';
    body.innerHTML=`<div class="st-metrics">${metric('language','中文理解')}${metric('concept','经济学概念')}</div>
      <p class="st-advice">${advice}</p>${content}
      <div class="st-line st-bottom"><small>本机记录 · 贝叶斯知识追踪估计，仅作练习参考，非考试分数。</small>
        ${records.length?'<button class="st-reference" id="st-reset">重置本轮</button>':''}</div>`;
    languagePicker($('st-lang'));
  }
  function resetLab(id){
    preset=['P05','P06'].includes(id)?id:'P03';
    replay=false;
    sim=scenario(preset);
  }
  function showLab(){
    const origin=replay?pid:preset;
    const slider=(k,name)=>`<label class="st-range"><span>${name}<strong id="st-pay-${k}"></strong></span>
      <input data-param="${k}" type="range" min="0" max="200" step="5" value="${sim[k]}" aria-label="${name}报酬"></label>`;
    const toggle=(k,name)=>`<label class="st-toggle"><input type="checkbox" data-param="${k}" ${sim[k]?'checked':''}>${name}</label>`;
    body.innerHTML=`<div class="st-line"><div><h3>${replay?pid+' 自测 · 用校园岗位复现本题':'小林选择了社团活动'}</h3>
      <p class="st-note">只比较放弃的收益，已知工作的其他收益与负担相同。</p></div>
      <div class="st-switch">${['P03','P05','P06'].map(k=>`<button data-preset="${k}">${k}</button>`).join('')}</div></div>
      <div class="st-columns"><section class="st-controls">
        ${slider('a','助教')}${slider('b','整理图书')}
        ${toggle('available','决定时助教岗位仍在')}
        ${toggle('overlap','两份工作时间重叠')}
        ${toggle('unknown','另有一份价值未知的兼职')}
      </section>
      <section class="st-outcome" aria-live="polite">
        <div class="st-kicker" id="st-status"></div>
        <strong id="st-cost"></strong>
        <div id="st-bars"></div><div id="st-formula"></div><p id="st-why"></p>
      </section></div>
      <div class="st-line st-bottom"><button class="st-reference" data-original="${origin}">回看 ${origin} 原文 ↗</button>
      <button class="st-reference" data-preset="${preset}">恢复课文条件</button>
      ${primary('quiz',replay?'返回本题':'双项自测')}</div>`;
    updateLab();
  }
  function updateLab(){
    const result=solve(sim);
    const initial=replay?{...scenario('P03'),...practiceBank[pid].simulation}:scenario(preset);
    const same=Object.keys(initial).every(k=>initial[k]===sim[k]);
    body.querySelectorAll('.st-switch button').forEach(b=>b.setAttribute('aria-pressed',String(!replay && b.dataset.preset===preset && same)));
    for(const k of ['a','b']) $('st-pay-'+k).textContent='¥ '+sim[k];
    for(const k of ['a','overlap']) body.querySelector('[data-param="'+k+'"]').disabled=!sim.available;
    $('st-status').textContent=(same?(replay?'自测条件':preset+' 原题'):'自定义条件')+' · 机会成本';
    $('st-cost').textContent=result.value===null?'信息不足':'¥ '+result.value;
    const bar=(label,value,active)=>`<div class="st-bar"><span>${label}</span><div class="st-track">
      <i style="width:${active?100*value/Math.max(sim.a,sim.b,1):0}%"></i></div><b>${active?'¥ '+value:'已取消'}</b></div>`;
    $('st-bars').innerHTML=bar('助教',sim.a,sim.available)+bar('图书',sim.b,true);
    $('st-formula').textContent=result.value===null?'新兼职的价值待确认':
      (sim.available?result.formula+' = '+result.value:'唯一可行工作 · '+result.value+' 元');
    $('st-why').textContent=result.why;
  }
  function handle(e){
    const btn=e.target.closest('button');
    if(!btn)return;
    const d=btn.dataset;
    if(btn.id==='st-close'){ dialog.close(); return; }
    if(d.original){
      dialog.close();
      scrollToPart(d.original,'center');
      $(d.original).querySelector('.em-paragraph').click();
      return;
    }
    if(d.tab || d.pid || d.book) challenge=null;
    if(btn.id==='st-challenge') challenge=challenge===null?-1:null;
    else if(d.choice!==undefined && challenge===-1) challenge=Number(d.choice);
    else if(btn.id==='st-replay'){
      replay=true;
      sim={...scenario('P03'),...practiceBank[pid].simulation};
      tab='lab';
    }else if(d.tab)tab=d.tab;
    else if(d.book){
      if(edition!==d.book) $('responses').querySelector('[data-teaching-edition]')?.remove();
      edition=d.book;
      saveLocal('edition',edition);
      refreshCard();
    }else if(d.pid){
      pid=d.pid; tab='map'; task=null; resetLab(pid);
    }else if(d.preset){pid=d.preset;task=null;resetLab(pid);}
    else if(d.pick!==undefined && task && task.pick===undefined){
      task.pick=Number(d.pick);
      records=clean([...records,task]);
      saveLocal(key,records);
      refreshCard();
    }else if(btn.id==='st-next'){task=nextQuestion();if(replay)resetLab(pid);}
    else if(btn.id==='st-reset'){
      btn.parentElement.innerHTML='<strong>清除此课的作答记录？</strong><button id="st-cancel">取消</button><button id="st-confirm">确认清除</button>';
      return;
    }else if(btn.id==='st-confirm'){
      records=[]; task=null;
      saveLocal(key,records);
      refreshCard();
    }else if(btn.id!=='st-cancel')return;
    draw();
  }
  return {mount,attach,edition:()=>edition};
})();
