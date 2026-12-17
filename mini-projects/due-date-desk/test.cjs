'use strict';
const test=require('node:test'), a=require('node:assert/strict'), calc=require('./logic.js');
const s={issue:'2026-03-06',term:2,lead:1,mode:'business',holidays:'2026-03-09'};
test('пропускает выходные и исключение',()=>a.deepEqual(calc(s),{due:'2026-03-11',reminder:'2026-03-10',elapsed:5,skipped:3,clamped:false}));
test('календарный режим сохраняет воскресенье',()=>a.equal(calc({...s,mode:'calendar'}).due,'2026-03-08'));
test('нулевой срок оставляет исходную дату',()=>{const r=calc({...s,term:0});a.equal(r.due,s.issue);a.equal(r.reminder,s.issue);a.equal(r.clamped,true)});
test('високосная дата и UTC',()=>a.equal(calc({...s,mode:'calendar',issue:'2024-02-28',term:1}).due,'2024-02-29'));
test('плохой ввод и переполнение',()=>{for(const bad of [{issue:'2026-02-30'},{term:1.5},{lead:''},{mode:'other'},{holidays:'среда'},{issue:'9999-12-31'}])a.throws(()=>calc({...s,...bad}))});
