// Indonesia-only presentation layer for the PC reader, 6417f44.
// Uses the project's existing selection, teaching-edition preference and rendering hooks.
(() => {
  const lang = document.getElementById('language');

  const byId = key => document.getElementById(key);
  const active = () => lang.value === 'id';
  const labels = {econ:'Biaya peluang',stats:'Rata-rata dan median',design:'Hierarki visual'};
  const cues = {
    P01:['时间稀缺','Waktu terbatas','Apa saja yang berlangsung pada Rabu sore?','找出周三下午同时进行的三项活动。'],
    P02:['可行选项','Pilihan yang tersedia','Pekerjaan mana saja yang bisa diambil Xiaolin?','先找出确实能接的工作，再看报酬。'],
    P03:['机会成本','Biaya peluang','Jika kamu memilih menonton film, apa yang kamu lewatkan?','看电影时，你放弃了阅读的收获。换成小林，她放弃的最佳选择是什么？'],
    P04:['时间互斥','Jadwal bentrok','Bisakah Xiaolin melakukan kedua pekerjaan itu sekaligus?','试着把两份工作画在同一条时间轴上。它们的时段重叠吗？'],
    P05:['条件变化','Perubahan kondisi','Kalau bukunya sudah dipinjam, apakah kamu masih bisa membacanya?','书借走了，阅读就不再可选。助教岗位取消后，还剩哪份工作？'],
    P06:['信息不足','Informasi belum cukup','Apa lagi yang perlu diketahui tentang pekerjaan baru itu?','新兼职的报酬是多少？小林怎么看这份工作？'],
    S01:['中位数','Median','Setelah diurutkan, siapa yang berada di tengah?','把通勤时间排好序，再找中间那位同学。'],
    S02:['极端值','Nilai ekstrem','Jika waktu terlama bertambah, apakah mediannya ikut berubah?','只改变最长的通勤时间，排在中间的数会变吗？'],
    D01:['视觉焦点','Titik fokus','Apa yang pertama kali kamu lihat pada poster?','第一眼看海报，你先看到了哪条信息？'],
    D02:['信息分组','Pengelompokan','Informasi apa saja yang sebaiknya diletakkan berdekatan?','想一想，把时间和地点放在一起有什么好处？']
  };
  const add = (tag,cls,body) => {
    const e=document.createElement(tag);
    e.className='emid '+cls;
    e.innerHTML=body;
    return e;
  };
  const panel=byId('responses'),intro=byId('intro'),article=byId('article');
  function decorate(){
    if(!active())return;
    const welcome=document.querySelector('#home .center');
    if(welcome&&!welcome.querySelector('.emid-hi')){
      welcome.prepend(add('div','emid-hi','<i aria-hidden="true"></i><span lang="id">Selamat datang</span><b>欢迎</b>'));
      welcome.querySelector('p').append(add('span','emid-tag','<span lang="id">Baca buku teks Mandarin dengan bantuan bahasa yang kamu kenal.</span>'));
      document.querySelector('.shelf h2').append(add('span','emid-shelf','<span lang="id">Rak buku</span>'));
    }
    const h=intro.querySelector('h1');
    if(h && typeof course!=='undefined' && course && labels[course.id] && !intro.querySelector('.emid-title'))
      h.after(add('span','emid-title','<span lang="id">'+labels[course.id]+'</span>'));
    for(const el of article.querySelectorAll('.em-paragraph')){
      const row=el.closest('.paragraph'),cue=cues[row?.id];
      if(!cue||row.querySelector('.emid-key'))continue;
      el.after(add('span','emid-key',cue[0]+'<span lang="id">'+cue[1]+'</span>'));
    }
  }
  function guide(){
    if(!active() || panel.querySelector('.emid-guide'))return;
    const quote=panel.querySelector('blockquote');
    if(!quote || typeof selected==='undefined' || !selected)return;
    const k=selected.id,cue=cues[k];
    if(!cue)return;
    if(selected.scope!=='paragraph' && selected.text?.trim()!==byId(k)?.querySelector('.original')?.textContent.trim())return;
    const card=add('section','emid-guide','<div><i aria-hidden="true"></i><strong>'+cue[0]+'</strong><span lang="id">'+cue[1]+'</span></div><p lang="id">'+cue[2]+'</p><p>'+cue[3]+'</p>');
    card.setAttribute('aria-label','小桌 · '+cue[0]);
    quote.after(card);
  }
  let entered=false;
  function refresh(){
    if(!active()){
      if(entered)document.querySelectorAll('.emid').forEach(e=>e.remove());
      entered=false;return;
    }
    entered=true;
    decorate();
    if(typeof study!=='undefined')study.suggestEdition('id');
    guide();
  }
  new MutationObserver(refresh).observe(byId('languageLabel'),{childList:true});
  new MutationObserver(guide).observe(panel,{childList:true});
  lang.addEventListener('change',refresh);
  refresh();
})();
