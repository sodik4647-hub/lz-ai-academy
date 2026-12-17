'use strict';
const test=require('node:test'), a=require('node:assert/strict'), calc=require('./logic.js');
const s={days:5,hours:6,fixed:4,reserve:20,tasks:'Прототип | 8\nВёрстка | 9\nПравки | 6'};
test('реалистичный перегруз',()=>a.deepEqual(calc(s),{count:3,capacity:1248,demand:1380,margin:-132,first:'Правки'}));
test('граница без перегруза и запятая',()=>{const r=calc({...s,days:1,hours:2.5,fixed:0,reserve:0,tasks:'А | 1,5\nБ | 1'});a.equal(r.margin,0);a.equal(r.first,null)});
test('100% резерв и пустые задачи',()=>a.equal(calc({...s,reserve:100,tasks:''}).margin,0));
test('неизвестный формат не пропускается',()=>a.throws(()=>calc({...s,tasks:'А | 1\nпросто текст'}),/Строка 2/));
test('нет отрицательной ёмкости и дробных дней',()=>{for(const bad of [{fixed:31},{days:3.5},{hours:25},{reserve:101}])a.throws(()=>calc({...s,...bad}))});
