'use strict';
const steps=[['caption',-1,'Подпись'],['body',0,'Основной текст'],['h3',1,'Подзаголовок'],['h2',2,'Глава'],['h1',3,'Заголовок']];
const fmt=n=>String(Number(n.toFixed(5)));
function scale(lo,hi,small,large,step){
  const values=[lo,hi,small,large,step];
  if(!values.every(Number.isFinite)||!Number.isInteger(lo)||!Number.isInteger(hi)||lo<240||hi>10000||hi<=lo)throw Error('Ширина: целые значения от 240 до 10000, правая граница больше левой.');
  if(small<10||large>64||small>large||step<1.05||step>1.8)throw Error('Кегль: от 10 до 64 px без убывания; шаг: 1,05–1,8.');
  return steps.map(([name,power,label])=>{
    const a=small*step**power,b=large*step**power,slope=(b-a)/(hi-lo),offset=(a-lo*slope)/16;
    const css=b===a?fmt(a/16)+'rem':'clamp('+fmt(a/16)+'rem, '+fmt(offset)+'rem + '+fmt(100*slope)+'vw, '+fmt(b/16)+'rem)';
    return {name,label,a,b,css,value:w=>Math.min(b,Math.max(a,a+(w-lo)*slope))};
  });
}
if(typeof module!=='undefined') module.exports={scale};
if(typeof document!=='undefined'){
 const $=id=>document.getElementById(id);
 function refresh(){
  $('notice').textContent='';
  try{
   const [lo,hi,a,b,s]=['lo','hi','small','large','step'].map(k=>$(k).valueAsNumber);
   const rows=scale(lo,hi,a,b,s);
   $('msg').textContent=''; $('copy').disabled=false;$('width').disabled=false;
   $('width').min=lo;$('width').max=hi;const w=Number($('width').value);
   $('current').textContent=String(w);$('specimen').replaceChildren();
   for(const r of rows){
    const tag=document.createElement('small'),t=document.createElement('p');
    tag.textContent=r.name+' / '+r.value(w).toFixed(1)+' px';t.textContent=r.label;t.style.fontSize=r.value(w)+'px';$('specimen').append(tag,t);
   }
   $('css').value=':root {\n'+rows.map(r=>'  --text-'+r.name+': '+r.css+';').join('\n')+'\n}';
  }catch(e){$('msg').textContent=e.message;$('css').value='';$('current').textContent='—';$('copy').disabled=true;$('width').disabled=true;$('specimen').replaceChildren();}
 }
 document.querySelectorAll('input').forEach(x=>x.oninput=refresh);
 $('copy').onclick=async()=>{try{await navigator.clipboard.writeText($('css').value);$('notice').textContent=' Скопировано.'}catch{$('css').select();$('notice').textContent=' Скопируйте выделенный CSS.'}};
 refresh();
}
