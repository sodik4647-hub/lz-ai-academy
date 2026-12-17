const test=require('node:test'),a=require('node:assert/strict'),{compose}=require('./app.js');
const std={w:1200,h:630,fg:'#ffffff',bg:'#121212'};
test('size and fallback label',()=>a.match(compose(std),/width="1200" height="630".*1200 × 630/));
test('XML punctuation is text',()=>{let s=compose({...std,label:'A < B & C "D"'});a.match(s,/A &lt; B &amp; C &quot;D&quot;/);a.ok(!s.includes('A < B'))});
test('clean unsupported control characters',()=>a.ok(!compose({...std,label:'ok\u0001here'}).includes('\u0001')));
test('toggling guide',()=>{a.match(compose({...std,frame:true}),/stroke-dasharray/);a.doesNotMatch(compose(std),/stroke-dasharray/)});
test('boundary sizes',()=>{for(const n of [32,4096])a.doesNotThrow(()=>compose({...std,w:n}));for(const n of [31,4097,100.1,NaN])a.throws(()=>compose({...std,h:n}))});
test('color and label validation',()=>{a.throws(()=>compose({...std,fg:'url(x)'}));a.throws(()=>compose({...std,label:'a'.repeat(65)}));a.doesNotThrow(()=>compose({...std,label:'a'.repeat(64)}))});
