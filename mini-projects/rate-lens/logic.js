'use strict';
function val(v,label,min=0,max=1e9){if(v===null||v===undefined||String(v).trim()===''||!Number.isFinite(Number(v))||Number(v)<min||Number(v)>max)throw new Error('Проверьте поле «'+label+'» ('+min+'…'+max+').');return Number(v)}
function calculate(s){const fee=val(s.fee,'Цена проекта'),cost=val(s.expenses,'Прямые расходы'),hours=val(s.hours,'Часы работы',0,1e5)+val(s.admin,'Организация',0,1e5),cut=val(s.cut,'Комиссия',0,99.99)/100,target=val(s.target,'Целевая ставка');if(hours===0)throw new Error('Добавьте хотя бы один рабочий или организационный час.');const net=fee*(1-cut)-cost;return {hours,net,commission:fee*cut,rate:net/hours,needed:Math.ceil((target*hours+cost)/(1-cut)),target}}
if(typeof module!=='undefined') module.exports = calculate;
