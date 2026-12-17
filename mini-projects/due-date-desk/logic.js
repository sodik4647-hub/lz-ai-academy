'use strict';
const day=86400000;
function parse(s){if(typeof s!=='string'||!/^\d{4}-\d{2}-\d{2}$/.test(s)||s.slice(0,4)<'1000')throw new Error('Введите дату в формате ГГГГ-ММ-ДД (год от 1000).');const t=Date.parse(s+'T00:00:00Z');if(!Number.isFinite(t)||new Date(t).toISOString().slice(0,10)!==s)throw new Error('Введена несуществующая дата: '+s);return t}
function iso(t){const s=new Date(t).toISOString();if(s.length!==24||s.slice(0,4)<'1000')throw new Error('Результат за пределами допустимых дат.');return s.slice(0,10)}
function days(s){if(!/^\d{1,4}$/.test(String(s))||Number(s)>3650)throw new Error('Срок и опережение должны быть целыми числами от 0 до 3650.');return Number(s)}
function calculate(s){const base=parse(s.issue),term=days(s.term),lead=days(s.lead);if(!['business','calendar'].includes(s.mode))throw new Error('Неизвестный режим.');const hs=String(s.holidays??'').trim().split(/[,;\s]+/).filter(Boolean);if(hs.length>1000)throw new Error('Допустимо до 1000 исключений.');const holidays=new Set(hs.map(parse));let t=base,skipped=0;for(let i=0;i<term;){t+=day;const dow=new Date(t).getUTCDay();if(s.mode==='business'&&(dow===0||dow===6||holidays.has(t)))skipped++;else i++}const reminder=Math.max(base,t-lead*day);return {due:iso(t),reminder:iso(reminder),elapsed:(t-base)/day,skipped,clamped:reminder!==t-lead*day}}
if(typeof module!=='undefined') module.exports = calculate;
