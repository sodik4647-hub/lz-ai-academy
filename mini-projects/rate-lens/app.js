'use strict';
const form=document.querySelector('#form'), result=document.querySelector('#result'), list=document.querySelector('#details'), note=document.querySelector('#note'), error=document.querySelector('#error');
const numbers=new Intl.NumberFormat('ru-RU',{maximumFractionDigits:2}); const n=x=>numbers.format(x);
function paint(){list.replaceChildren();note.textContent='';error.textContent='';
try{const r=calculate(Object.fromEntries(new FormData(form)));const [headline,rows,hint]=presentation(r);result.textContent=headline;for(const [a,b] of rows){const line=document.createElement('div'), label=document.createElement('dt'),value=document.createElement('dd');label.textContent=a;value.textContent=b;line.append(label,value);list.append(line)}note.textContent=hint}
catch(e){result.textContent='Нет расчёта';error.textContent=e.message}}
form.addEventListener('submit',e=>{e.preventDefault();paint()});
form.addEventListener('input',()=>{result.textContent='Нажмите «Пересчитать»';list.replaceChildren();note.textContent='';error.textContent=''});
function presentation(r){return [n(r.rate)+' ₽/ч',[['Всё время',n(r.hours)+' ч'],['Комиссия',n(r.commission)+' ₽'],['После расходов и комиссии',n(r.net)+' ₽'],['Цена для целевой ставки',n(r.needed)+' ₽']],r.net<0?'Расходы превышают поступления.':r.rate>=r.target?'Целевая ставка достигнута.':'Текущая цена не покрывает целевую ставку.']}
paint();
