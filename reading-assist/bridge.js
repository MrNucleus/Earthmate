function readMode() {
  if (window.earthMateQt) return window.earthMateQt.mode();
  return fetch('/health', {cache:'no-store'}).then(r => r.json());
}

async function requestAssist(payload) {
  if (window.earthMateQt) return window.earthMateQt.request(payload);
  const response = await fetch('/api/v1/reading/assist', {
    method:'POST', headers:{'Content-Type':'application/json'},
    signal:AbortSignal.timeout(30000), body:JSON.stringify(payload)
  });
  if (!response.ok) throw Error();
  return response.json();
}

function attachAssist(item) {
  if (course.id !== 'econ' || !/^P0[1-6]$/.test(item.id)) return;
  const panel = $('responses');
  const status = $('mate').querySelector('header small');
  if (status) {
    status.textContent = '正在检查连接…';
    readMode().then(data => {
      status.textContent = data.mode === 'ai' ? 'DeepSeek · AI' : local(['教材示例','Demo','Demo','Mẫu']);
    }).catch(() => { status.textContent = '连接不可用'; });
  }
  const box = panel.querySelector('.guidance');
  const whole = item.scope === 'paragraph' || item.text.trim() === paragraphs[item.id][0].trim();
  const heading = panel.querySelector('blockquote small');
  heading.textContent = item.id + ' · ' + (whole ? local(['段落解读','Paragraph','Paragraf','Đoạn văn']) :
    local(['选文释义','Selection','Pilihan','Đoạn chọn']));
  if (whole) {
    item.scope = 'paragraph';
    study.attach(panel,item);
    const guide = paragraphGuides[item.id];
    const quote = panel.querySelector('blockquote');
    const original = document.createElement('details');
    const summary = document.createElement('summary');
    summary.textContent = local(['查看整段原文','Full paragraph','Teks lengkap','Toàn đoạn']);
    const fullQuote = $('quote');
    original.append(summary, fullQuote);
    fullQuote.textContent = paragraphs[item.id][0];
    quote.append(original);
    box.replaceChildren();
    box.lang = 'zh';
    for (const lang of new Set(['zh', language])) {
      const [idea, reasoning] = guide[lang].split('\n');
      const section = document.createElement('section');
      section.lang = lang;
      section.className = 'paragraph-guide';
      const main = document.createElement('strong');
      const body = document.createElement('p');
      main.textContent = idea;
      body.textContent = reasoning;
      section.append(main,body);
      box.append(section);
    }
    if (['P03','P05'].includes(item.id)) attachVideo(box, item);
  }
  const label = document.createElement('small');
  label.textContent = whole ? local(['段落主旨','Main idea','Gagasan utama','Ý chính']) : local(['教材示例','Textbook example','Contoh buku','Ví dụ mẫu']);
  box.prepend(label);
  const action = document.createElement('button');
  action.textContent = whole ? local(['AI 深入解读','Explore with AI','Bahas dengan AI','Phân tích với AI']) : local(['请 AI 解释','Ask AI','Tanya AI','Hỏi AI']);
  box.append(action);
  const draftBox = $('draft');
  draftBox.maxLength = 500;
  const form = panel.querySelector('form');
  form.querySelector('button').textContent = local(['AI 核对','AI check','Cek AI','AI kiểm tra']);
  const result = document.createElement('div');
  result.setAttribute('aria-live','polite');
  const send = async check => {
    const input = check ? draftBox.value.trim() : '';
    if (check && !input) return;
    const submit = form.querySelector('button');
    action.disabled = submit.disabled = true;
    if (check) form.after(result); else box.append(result);
    result.textContent = local(['正在查询…','Loading…','Memuat…','Đang tải…']);
    const edition=whole?study.edition():'base';
    if (whole) result.dataset.teachingEdition=edition;
    try {
      const data = await requestAssist({
        courseId:'microeconomics',chapterId:'opportunity-cost',paragraphId:item.id,
        selectedText:whole ? paragraphs[item.id][0] : item.text,language,
        task:check?'check':'explain',studentInput:input,edition
      });
      if (selected !== item || !box.isConnected || !result.isConnected) return;
      if (check && input !== draftBox.value.trim()) { result.remove(); return; }
      result.replaceChildren();
      const tag = document.createElement('strong');
      tag.textContent = data.source === 'ai' ? 'DeepSeek · AI' :
        local(['预设示例 · 未进行 AI 判断','Demo · no AI evaluation','Demo · tanpa evaluasi AI','Mẫu · chưa đánh giá AI']);
      if (whole && !check && data.source !== 'ai') {
        tag.textContent = local(['当前为教材解读，AI 未连接','AI unavailable','AI tidak tersedia','AI không khả dụng']);
        result.append(tag);
        return;
      }
      result.append(tag);
      for (const text of new Set([data.result.explanation,data.result.translation])) {
        const p = document.createElement('p');
        p.textContent = text;
        result.append(p);
      }
      const links = document.createElement('div');
      links.className = 'refs';
      for (const ref of data.evidence) {
        const button = document.createElement('button');
        button.dataset.evidence = ref.paragraphId;
        button.textContent = ref.paragraphId + ' ↗';
        button.title = ref.quote;
        links.append(button);
      }
      result.append(links);
    } catch {
      result.textContent = local(['服务不可用，请重试','Unavailable. Retry.','Coba lagi','Hãy thử lại']);
    } finally { action.disabled = submit.disabled = false; }
  };
  action.onclick = () => send(false);
  draftBox.addEventListener('input', () => { if (form.nextElementSibling === result) result.remove(); });
  form.addEventListener('submit', event => {
    event.preventDefault();
    event.stopImmediatePropagation();
    send(true);
  }, true);
}

function attachVideo(box, item) {
  const film = document.createElement('section');
  film.className = 'mate-film';
  film.setAttribute('aria-label','动画讲解');
  film.innerHTML = `<div class="film-head"><strong>动画讲解</strong><span>校园案例 · 00:10</span></div>
    <div class="film-screen">
      <video playsinline preload="none" poster="/api/v1/animation/poster" aria-label="机会成本教学视频"></video>
      <button type="button" class="film-play"><span aria-hidden="true">▶</span> 播放视频</button>
    </div>
    <div class="film-notes" hidden><p lang="zh"></p><p></p></div>`;
  const video = film.querySelector('video');
  const play = film.querySelector('button');
  const notes = film.querySelector('.film-notes');
  const [zh,sub] = notes.children;
  sub.lang = language;
  sub.hidden = language === 'zh';
  let last;
  function update() {
    const key = video.currentTime < 5 ? 'P01' : item.id;
    if (key === last) return;
    last = key;
    zh.textContent = answers[key][0];
    sub.textContent = local(answers[key]);
  }
  video.ontimeupdate = update;
  video.onplaying = () => {
    play.hidden = true;
    video.controls = true;
    notes.hidden = false;
    update();
  };
  video.onerror = () => {
    play.hidden = false;
    play.textContent = '重试播放';
    video.controls = false;
    last = null;
    notes.hidden = false;
    zh.textContent = '暂时无法播放，请检查本地视频缓存。';
    sub.textContent = '';
  };
  play.onclick = () => {
    video.src = '/api/v1/animation/campus';
    video.play().catch(() => {
      if (!video.error) {
        video.controls = true;
        play.hidden = true;
      }
    });
  };
  const watch = document.createElement('button');
  watch.className = 'film-jump';
  watch.type = 'button';
  watch.textContent = '▶ 播放讲解 · 00:10';
  watch.onclick = () => {
    const panel = $('responses');
    const top = film.getBoundingClientRect().top - panel.getBoundingClientRect().top;
    panel.scrollTop += top - 12;
    if (!video.src || video.error) play.click();
    else video.play().catch(() => { video.controls = true; });
  };
  $('responses').querySelector('blockquote').append(watch);
  box.after(film);
}

function updateParagraphUI() {
  if (course?.id !== 'econ') return;
  study.mount();
  for (const paragraph of document.querySelectorAll('#article .paragraph')) {
    const id = paragraph.id;
    if (!/^P0[1-6]$/.test(id)) continue;
    let button = paragraph.querySelector('.em-paragraph');
    if (!button) {
      button = document.createElement('button');
      button.type = 'button';
      button.className = 'em-paragraph';
      paragraph.querySelector('.original').parentElement.append(button);
      button.onclick = () => {
        const original = paragraph.querySelector('.original');
        const text = paragraphs[id][0];
        pending = {id, text, scope:'paragraph', start:original.textContent.indexOf(text), top:original.getBoundingClientRect().top};
        $('ask').click();
      };
    }
    button.textContent = '段落解读';
    button.setAttribute('aria-label',button.textContent+' '+id);
  }
}
