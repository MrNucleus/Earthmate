// All money amounts in this activity are integers in CNY. The club is the chosen option.
const learningCore = (() => {
  const ids = ['P01','P02','P03','P04','P05','P06'];
  function scenario(id) {
    return {a:80,b:50,available:!['P05','P06'].includes(id),overlap:true,unknown:id==='P06'};
  }
  function solve({a,b,available,overlap,unknown}) {
    if (![a,b].every(v=>Number.isInteger(v) && v>=0 && v<=200) ||
        ![available,overlap,unknown].every(v=>typeof v==='boolean')) throw new Error('Invalid scenario');
    if (unknown) return {value:null, formula:'?', why:'新兼职的报酬和个人评价未知。先补全它的价值，再和已知方案比较。'};
    if (!available) return {value:b, formula:String(b), why:'做决定前助教岗位已取消，只有整理图书仍可选。'};
    if (!overlap) return {value:a+b, formula:a+' + '+b, why:'两份工作可在社团活动占用的时间内先后完成，合起来是一个可行方案。'};
    return {value:Math.max(a,b), formula:'max('+a+', '+b+')',
      why:'工作时间冲突，只能选一份。'+(a===b?'两份报酬相同，任选一份的价值都一样。':a>b?'助教的报酬更高。':'整理图书的报酬更高。')};
  }
  // BKT with equal priors for the two skills. Pilot parameters, not exam scores.
  function estimate(answers) {
    let p = .5;
    for (const correct of answers) {
      const mastered = p * (correct ? .9 : .1);
      const learning = (1-p) * (correct ? 1/3 : 2/3);
      const posterior = mastered / (mastered + learning);
      p = posterior + (1-posterior)*.12;
    }
    return answers.length ? Math.round(100*p) : null;
  }
  function clean(records) {
    const seen = new Set();
    return (Array.isArray(records)?records:[]).filter(row=>{
      if (!row || !ids.includes(row.id) || !['language','concept'].includes(row.skill) ||
          !Number.isInteger(row.pick) || row.pick<0 || row.pick>2) return false;
      const key = row.id+row.skill;
      if (seen.has(key)) return false;
      seen.add(key);
      return true;
    }).map(({id,skill,pick})=>({id,skill,pick}));
  }
  function profile(records) {
    const result = {};
    for (const skill of ['language','concept']) {
      const hits = records.filter(r=>r.skill===skill).map(r=>r.pick===0);
      result[skill]={count:hits.length, correct:hits.filter(Boolean).length, estimate:estimate(hits)};
    }
    const l=result.language, c=result.concept;
    result.focus = !l.count || !c.count ? 'start' : l.estimate<65 ?
      (c.estimate<65?'both':'language') : (c.estimate<65?'concept':'transfer');
    return result;
  }
  return {ids,scenario,solve,estimate,clean,profile};
})();
if (typeof module !== 'undefined' && module.exports) module.exports=learningCore;
