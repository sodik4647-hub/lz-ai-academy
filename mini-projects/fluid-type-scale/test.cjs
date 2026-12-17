const test=require('node:test'),a=require('node:assert/strict'),{scale}=require('./app.js');
const build=()=>scale(360,1280,16,20,1.25);
test('named levels',()=>a.deepEqual(build().map(r=>r.name),['caption','body','h3','h2','h1']));
test('both endpoints, clamping',()=>{let r=build()[1];a.equal(r.value(0),16);a.equal(r.value(360),16);a.equal(r.value(1280),20);a.equal(r.value(9999),20)});
test('midpoint',()=>a.equal(build()[1].value(820),18));
test('actual emitted coefficients reproduce anchors',()=>{for(const r of build()){let [min,k,m,max]=r.css.match(/-?\d+(?:\.\d+)?/g).map(Number);a.ok(Math.abs((k*16+m*360/100)-r.a)<.001);a.ok(Math.abs((k*16+m*1280/100)-r.b)<.001);a.ok(Math.abs(min*16-r.a)<.001&&Math.abs(max*16-r.b)<.001)}});
test('constant base',()=>a.equal(scale(360,1280,16,16,1.25)[1].css,'1rem'));
test('reject invalid boundaries',()=>{for(const v of [[360,360,16,20,1.25],[361.4,420,16,20,1.25],[360,800,19,16,1.25],[300,900,16,20,NaN],[360,800,16,60,2]])a.throws(()=>scale(...v))});
