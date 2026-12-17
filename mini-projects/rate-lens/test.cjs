'use strict';
const test=require('node:test'), a=require('node:assert/strict'), calc=require('./logic.js');
const s={fee:30000,expenses:3000,hours:18,admin:6,cut:5,target:1200};
test('пример: комиссия и неоплачиваемое время',()=>{const r=calc(s);a.equal(r.rate,1062.5);a.equal(r.net,25500);a.equal(r.needed,33474)});
test('убыток виден, не заменяется нулём',()=>a.equal(calc({...s,expenses:30000}).net,-1500));
test('без часов расчёт невозможен',()=>a.throws(()=>calc({...s,hours:0,admin:0}),/час/));
test('отрицательные, пустые, 100% и бесконечность отвергаются',()=>{for(const bad of [{cut:100},{hours:-1},{fee:''},{expenses:Infinity}])a.throws(()=>calc({...s,...bad}))});
test('только время на организацию допустимо',()=>a.equal(calc({...s,hours:0,admin:2}).rate,12750));
