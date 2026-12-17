'use strict';
function hex(value) {
  const match = /^#?([a-f0-9]{3}|[a-f0-9]{6})$/i.exec(String(value).trim());
  if (!match) throw new RangeError('HEX: три или шесть цифр 0–9, A–F');
  const digits=match[1].toLowerCase();
  return '#'+(digits.length===3 ? [...digits].map(v=>v+v).join('') : digits);
}
function luminance(value) {
  const rgb=hex(value).slice(1).match(/../g).map(pair=>parseInt(pair,16)/255)
    .map(v=>v<=0.04045 ? v/12.92 : ((v+0.055)/1.055)**2.4);
  return rgb[0]*0.2126+rgb[1]*0.7152+rgb[2]*0.0722;
}
function contrast(a,b) {
  const l1=luminance(a), l2=luminance(b);
  return (Math.max(l1,l2)+0.05)/(Math.min(l1,l2)+0.05);
}
const verdicts=r=>[4.5,7,3,4.5].map(t=>r>=t);
if(typeof module!=='undefined') module.exports={hex,luminance,contrast,verdicts};
if(typeof document!=='undefined'){
  const $=id=>document.getElementById(id);
  function paint() {
    $('notice').textContent='';
    let valid=true;
    for(const id of ['fg','bg']){
      try { $(id+'pick').value=hex($(id).value); $(id).removeAttribute('aria-invalid'); }
      catch {valid=false; $(id).setAttribute('aria-invalid','true');}
    }
    $('copy').disabled=!valid; $('swap').disabled=!valid;
    $('msg').textContent=valid?'':'Проверьте HEX: нужны три или шесть цифр 0–9, A–F.';
    $('sample').hidden=!valid;
    const a=valid?hex($('fg').value):'', b=valid?hex($('bg').value):'';
    const ratio=valid?contrast(a,b):0;
    $('ratio').textContent=valid?ratio.toFixed(2)+' : 1':'—';
    verdicts(ratio).forEach((ok,i)=>$('r'+i).textContent=valid?(ok?'Да':'Нет'):'—');
    $('sample').style.color=a; $('sample').style.backgroundColor=b;
    $('snippet').value=valid?'color: '+a+';\nbackground-color: '+b+';':'';
  }
  for(const id of ['fg','bg']){
    $(id).addEventListener('input',paint);
    $(id+'pick').addEventListener('input',()=>{$(id).value=$(id+'pick').value;paint()});
  }
  $('swap').onclick=()=>{[$('fg').value,$('bg').value]=[$('bg').value,$('fg').value];paint()};
  $('copy').onclick=async()=>{try{await navigator.clipboard.writeText($('snippet').value);$('notice').textContent=' CSS скопирован.'}
    catch{$('snippet').focus();$('snippet').select();$('notice').textContent=' Текст выделен. Скопируйте его вручную.'}};
  paint();
}
