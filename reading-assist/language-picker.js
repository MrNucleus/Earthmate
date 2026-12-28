// Enhance the existing selects, keeping their change events and independent preferences.
function languagePicker(select) {
  if (!select || !('showPopover' in HTMLElement.prototype)) return;
  const quiz = select.id === 'st-lang';
  const title = quiz ? '自测辅助语言' : '对照语言';
  const names = {
    zh:['中文', quiz ? '' : '仅原文'],
    en:['English','英语'],
    id:['Bahasa Indonesia','印尼语'],
    vi:['Tiếng Việt','越南语'],
    th:['ไทย','泰语']
  };
  const anchor = quiz ? select : select.closest('.language');
  const trigger = document.createElement('button');
  trigger.type='button';
  trigger.className='lp-trigger';
  trigger.id=select.id+'-trigger';
  trigger.setAttribute('aria-haspopup','listbox');
  trigger.innerHTML=`<svg class="lp-globe" viewBox="0 0 24 24" aria-hidden="true">
    <circle cx="12" cy="12" r="9.3"/><ellipse cx="12" cy="12" rx="4.1" ry="9.3"/>
    <path d="M3 12h18M5 6.5q7 2.4 14 0M5 17.5q7-2.4 14 0"/></svg>
    <span></span><svg class="lp-arrow" viewBox="0 0 16 16" aria-hidden="true"><path d="m4 6 4 4 4-4"/></svg>`;

  const menu = document.createElement('div');
  menu.className='lp-menu';
  menu.id=select.id+'-menu';
  menu.popover='auto';
  menu.setAttribute('role','listbox');
  menu.setAttribute('aria-label',title);
  menu.innerHTML='<div class="lp-title" aria-hidden="true">'+title+'</div>';
  const rows = Array.from(select.options, ({value})=>{
    const [name, translation]=names[value];
    const row=document.createElement('div');
    row.setAttribute('role','option');
    row.tabIndex=-1;
    row.dataset.lang=value;
    row.innerHTML=`<span class="lp-code" aria-hidden="true">${value==='zh'?'中':value.toUpperCase()}</span>
      <span lang="${value}">${name}</span><span class="lp-translation">${translation}</span>
      <svg viewBox="0 0 20 20" aria-hidden="true"><path d="m4 10 4 4 8-8"/></svg>`;
    row.onclick=()=>{
      menu.hidePopover();
      if (select.value!==value) {
        select.value=value;
        select.dispatchEvent(new Event('change',{bubbles:true}));
      }
      // A quiz change redraws the question and its picker.
      document.getElementById(trigger.id)?.focus({preventScroll:true});
    };
    menu.append(row);
    return row;
  });
  trigger.setAttribute('aria-controls',menu.id);
  trigger.popoverTargetElement=menu;
  anchor.hidden=true;
  anchor.after(trigger,menu);

  function sync(){
    const code=select.value;
    const label=trigger.querySelector('span');
    label.lang=code;
    label.textContent=names[code][0];
    trigger.setAttribute('aria-label',title+'，'+label.textContent);
    for(const row of rows) row.setAttribute('aria-selected',String(row.dataset.lang===code));
  }
  sync();
  select.addEventListener('change',sync);

  const shown=()=>menu.matches(':popover-open');
  function position(){
    const box=trigger.getBoundingClientRect();
    const w=document.documentElement.clientWidth;
    const need=rows.length*46+60;
    const up=(quiz && box.top>=need) || (innerHeight-box.bottom<need && box.top>innerHeight-box.bottom);
    menu.style.right=Math.max(10,Math.min(w-box.right,w-286))+'px';
    menu.style.top=up?'auto':box.bottom+7+'px';
    menu.style.bottom=up?innerHeight-box.top+7+'px':'auto';
    menu.style.maxHeight=Math.max(72,(up?box.top:innerHeight-box.bottom)-17)+'px';
  }
  menu.addEventListener('beforetoggle',e=>{
    const opening=e.newState==='open';
    trigger.setAttribute('aria-expanded',String(opening));
    const scroller=trigger.closest('.st-body');
    if(opening){
      position();
      window.addEventListener('resize',position);
      scroller?.addEventListener('scroll',position);
    }else{
      window.removeEventListener('resize',position);
      scroller?.removeEventListener('scroll',position);
    }
  });
  menu.addEventListener('toggle',()=>{
    if(!shown()) return;
    position();
    const current=rows[select.selectedIndex];
    current?.focus({preventScroll:true});
    current?.scrollIntoView({block:'nearest',behavior:'instant'});
  });
  trigger.onkeydown=e=>{
    if(['ArrowDown','ArrowUp'].includes(e.key)){
      e.preventDefault();
      if(!shown()) menu.showPopover();
    }
  };
  menu.onkeydown=e=>{
    const i=rows.indexOf(document.activeElement);
    const next={ArrowDown:(i+1)%rows.length,ArrowUp:(i+rows.length-1)%rows.length,
      Home:0,End:rows.length-1};
    if(e.key==='Tab'){menu.hidePopover(); trigger.focus({preventScroll:true});return;}
    if(!Object.hasOwn(next,e.key) && !['Escape','Enter',' '].includes(e.key)) return;
    e.preventDefault();
    e.stopPropagation();
    if(e.key==='Escape'){
      menu.hidePopover();
      trigger.focus({preventScroll:true});
    }else if(Object.hasOwn(next,e.key)) rows[next[e.key]].focus();
    else rows[i]?.click();
  };
  menu.addEventListener('focusout',e=>{
    if(e.relatedTarget && e.relatedTarget!==trigger && !menu.contains(e.relatedTarget) && shown()) menu.hidePopover();
  });
}

