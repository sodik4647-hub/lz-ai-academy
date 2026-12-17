'use strict';
const form=document.querySelector('#form'), result=document.querySelector('#result'), list=document.querySelector('#details'), note=document.querySelector('#note'), error=document.querySelector('#error');
const numbers=new Intl.NumberFormat('ru-RU',{maximumFractionDigits:2}); const n=x=>numbers.format(x);
function paint(){list.replaceChildren();note.textContent='';error.textContent='';
try{const r=calculate(Object.fromEntries(new FormData(form)));const [headline,rows,hint]=presentation(r);result.textContent=headline;for(const [a,b] of rows){const line=document.createElement('div'), label=document.createElement('dt'),value=document.createElement('dd');label.textContent=a;value.textContent=b;line.append(label,value);list.append(line)}note.textContent=hint}
catch(e){result.textContent='Нет расчёта';error.textContent=e.message}}
form.addEventListener('submit',e=>{e.preventDefault();paint()});
form.addEventListener('input',()=>{result.textContent='Нажмите «Пересчитать»';list.replaceChildren();note.textContent='';error.textContent=''});
function presentation(r){const h=x=>n(x/60)+' ч';return [(r.margin<0?'Перегруз: ':'Свободно: ')+h(Math.abs(r.margin)),[['Доступно на задачи',h(r.capacity)],['Запланировано',h(r.demand)],['Задач',String(r.count)]],r.first?'Первая за пределами бюджета: '+r.first+'. Перенесите её, сократите объём или освободите время.':'Все задачи помещаются в бюджет недели.']}
paint();
