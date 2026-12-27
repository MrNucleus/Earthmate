const test = require('node:test');
const assert = require('node:assert/strict');
const {ids,scenario,solve,estimate,clean,profile} = require('./learning-core.js');
const bank = require('./practice.json');

test('Textbook decisions are reproducible, including missing information', () => {
  assert.deepEqual(ids.map(id=>solve(scenario(id)).value), [80,80,80,80,50,null]);
  assert.equal(solve({...scenario('P05'),overlap:false}).value,50);
  assert.equal(solve({...scenario('P03'),overlap:false,unknown:true}).value,null);
  for (const a of [0,30,50,200]) for (const b of [0,50,100,200]) {
    const state={...scenario('P03'),a,b};
    assert.equal(solve(state).value,Math.max(a,b));
    assert.equal(solve({...state,overlap:false}).value,a+b);
    assert.equal(solve({...state,available:false}).value,b);
  }
  for (const a of [NaN, -5, 205, 1.5, '50']) assert.throws(()=>solve({...scenario('P03'),a}));
  assert.throws(()=>solve({...scenario('P03'),available:'false'}));
});

test('All transfer question keys match the solver and all five languages have three choices', () => {
  const cases=[{available:false,b:35},{a:45,b:60},{a:90,b:40},{a:30,b:55,overlap:false},
    {a:120,b:65,available:false},{a:70,unknown:true}];
  assert.deepEqual(Object.keys(bank),ids);
  for (const [i,id] of ids.entries()) {
    const q=bank[id];
    assert.equal(q.options[0],solve({...scenario('P03'),...cases[i]}).value);
    assert.equal(q.options[0],solve({...scenario('P03'),...q.simulation}).value);
    assert.equal(new Set(q.options).size,3);
    assert.equal(q.task.length,5);
    assert.equal(q.gloss.length,5);
    assert.ok(q.task.every(v=>v.trim()));
    assert.ok(q.gloss.every(opts=>opts.length===3 && new Set(opts).size===3 && opts.every(v=>v.trim())));
  }
});

test('BKT updates the two skills independently and steers the next suggestion', () => {
  assert.equal(estimate([]),null);
  assert.equal(estimate([true]),76);
  assert.equal(estimate([false]),23);
  assert.ok(estimate([true,true])>estimate([true]));
  assert.ok(estimate([false,false])<estimate([false]));
  const pair=(l,c)=>profile([{id:'P03',skill:'language',pick:l},{id:'P03',skill:'concept',pick:c}]);
  assert.equal(profile([]).focus,'start');
  assert.equal(pair(1,0).focus,'language');
  assert.equal(pair(0,1).focus,'concept');
  assert.equal(pair(2,1).focus,'both');
  assert.equal(pair(0,0).focus,'transfer');
  assert.deepEqual(pair(0,0).concept,pair(1,0).concept);
});

test('Keep only valid first answers, without extra fields', () => {
  const row={id:'P03',skill:'language',pick:1};
  assert.deepEqual(clean({}),[]);
  assert.deepEqual(clean([null,{}, {...row,pick:-1},{...row,skill:'test'},{...row,id:'P09'},
    {...row,extra:'x'},{...row,pick:0}]), [row]);
});
