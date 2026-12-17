'use strict';
function escapeXML(v){return v.replace(/[&<>"']/g,ch=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&apos;'})[ch])}
function compose({w,h,bg,fg,label='',frame=false}){
  if(![w,h].every(n=>Number.isInteger(n)&&n>=32&&n<=4096))throw Error('Размеры: целые числа от 32 до 4096 px.');
  if(![fg,bg].every(v=>typeof v==='string' && /^#[0-9a-f]{6}$/i.test(v)))throw Error('Цвета: шесть HEX-цифр после #.');
  if(typeof label!=='string'||Array.from(label).length>64)throw Error('Подпись: не больше 64 символов.');
  const clean=Array.from(label).filter(c=>{const n=c.codePointAt(0);return n>=32 && !(n>=0xd800&&n<=0xdfff) && !(n===0xfffe||n===0xffff)}).join('').trim();
  const text=clean||w+' × '+h;
  const font=Math.min(h*.18,w*.8/Math.max(1,Array.from(text).length));
  const size=+font.toFixed(2), margin=frame?'<rect x="5%" y="5%" width="90%" height="90%" fill="none" stroke="'+fg+'" stroke-opacity=".5" stroke-dasharray="6 6"/>':'';
  return '<svg xmlns="http://www.w3.org/2000/svg" width="'+w+'" height="'+h+'" viewBox="0 0 '+w+' '+h+'"><title>'+escapeXML(text)+'</title><rect width="100%" height="100%" fill="'+bg+'"/>'+margin+'<text x="50%" y="50%" dominant-baseline="central" text-anchor="middle" fill="'+fg+'" font-family="system-ui,sans-serif" font-size="'+size+'">'+escapeXML(text)+'</text></svg>';
}
if(typeof module!=='undefined')module.exports={compose};
if(typeof document!=='undefined'){
 const $=id=>document.getElementById(id);
 let url='';
 function paint(){
  if(url){URL.revokeObjectURL(url);url=''}
  try{
   const w=$('w').valueAsNumber,h=$('h').valueAsNumber;
   const opts={w,h,fg:$('fg').value,bg:$('bg').value,label:$('label').value,frame:$('frame').checked};
   const svg=compose(opts),blob=new Blob([svg],{type:'image/svg+xml;charset=utf-8'});url=URL.createObjectURL(blob);
   $('image').src=url;$('download').href=url;$('download').download='placeholder-'+w+'x'+h+'.svg';$('download').removeAttribute('aria-disabled');$('stats').textContent=w+' × '+h+' px · '+blob.size+' байт';$('source').value=svg;$('msg').textContent='';
  } catch(e){$('image').removeAttribute('src');$('source').value='';$('stats').textContent='';$('download').removeAttribute('href');$('download').setAttribute('aria-disabled','true');$('msg').textContent=e.message}
 }
 $('preset').onchange=()=>{if($('preset').value){[$('w').value,$('h').value]=$('preset').value.split('x');paint()}};
 for(const id of ['w','h','fg','bg','label','frame'])$(id).oninput=()=>{if(id==='w'||id==='h')$('preset').value='';paint()};
 addEventListener('pagehide',e=>{if(!e.persisted&&url)URL.revokeObjectURL(url)});paint();
}
