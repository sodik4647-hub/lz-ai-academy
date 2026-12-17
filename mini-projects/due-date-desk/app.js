'use strict';
const form=document.querySelector('#form'), result=document.querySelector('#result'), list=document.querySelector('#details'), note=document.querySelector('#note'), error=document.querySelector('#error');
const numbers=new Intl.NumberFormat('ru-RU',{maximumFractionDigits:2}); const n=x=>numbers.format(x);
function paint(){list.replaceChildren();note.textContent='';error.textContent='';
try{const r=calculate(Object.fromEntries(new FormData(form)));const [headline,rows,hint]=presentation(r);result.textContent=headline;for(const [a,b] of rows){const line=document.createElement('div'), label=document.createElement('dt'),value=document.createElement('dd');label.textContent=a;value.textContent=b;line.append(label,value);list.append(line)}note.textContent=hint}
catch(e){result.textContent='Нет расчёта';error.textContent=e.message}}
form.addEventListener('submit',e=>{e.preventDefault();paint()});
form.addEventListener('input',()=>{result.textContent='Нажмите «Пересчитать»';list.replaceChildren();note.textContent='';error.textContent=''});
function presentation(r){const fmt=d=>new Intl.DateTimeFormat('ru-RU',{weekday:'short',day:'numeric',month:'short',year:'numeric',timeZone:'UTC'}).format(new Date(d+'T00:00:00Z'));return [fmt(r.due),[['Напоминание',fmt(r.reminder)],['Календарных дней',n(r.elapsed)],['Пропущено выходных и исключений',n(r.skipped)]],r.clamped?'Напоминание перенесено на дату выставления: раньше неё счёта ещё не было.':'Напоминание показано только на экране. Ничего не отправлено.']}
paint();
