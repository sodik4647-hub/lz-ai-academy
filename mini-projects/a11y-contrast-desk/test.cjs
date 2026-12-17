const test=require('node:test'), a=require('node:assert/strict');
const {hex,luminance,contrast,verdicts}=require('./app.js');
test('HEX forms',()=>{a.equal(hex(' AbC '),'#aabbcc');a.equal(hex('#Fe3456'),'#fe3456')});
test('reject alpha, names, partial',()=>{for(const s of ['#ffff','red','#ab','12345678','12 3456'])a.throws(()=>hex(s))});
test('white and black',()=>{a.equal(contrast('#000','#fff'),21);a.equal(contrast('#0af','#0af'),1)});
test('symmetric',()=>a.equal(contrast('#e4aa09','#624203'),contrast('#624203','#e4aa09')));
test('linear channel boundary',()=>a.ok(Math.abs(luminance('#0a0a0a')-10/255/12.92)<1e-12));
test('known failing gray',()=>{const r=contrast('#777','#fff');a.ok(r>4.47&&r<4.49);a.deepEqual(verdicts(r),[false,false,true,false])});
test('unrounded thresholds',()=>{a.deepEqual(verdicts(4.4999),[false,false,true,false]);a.deepEqual(verdicts(7),[true,true,true,true])});
