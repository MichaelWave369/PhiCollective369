'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict'),vm=require('node:vm');
const text=fs.readFileSync(process.argv[2],'utf8');
const [_,code]=text.match(/<script>([\s\S]*)<\/script>/);
assert.equal((text.match(/<script>/g)||[]).length,1);
assert.ok(!/(fetch\(|XMLHttpRequest|sendBeacon|WebSocket|https?:\/\/)/.test(text));
let saved, added={}, lastForm, painted=0;
const fakeGraphics=new Proxy({}, {get:(o,k)=>k==='createRadialGradient'?()=>({addColorStop(){}}):()=>{painted++}});
function elt(q){
 return added[q]??=( {classList:{toggle(){}},width:0,height:0,clientWidth:724,clientHeight:320,isConnected:true,
    getContext(){return fakeGraphics},scrollIntoView(){},select(){},showModal(){this.open=true},close(){this.open=false},
    click(){saved=this.download},textContent:'',set innerHTML(value){this._html=value; if(q==='#app') lastForm=value},get innerHTML(){return this._html||''}});
}
const box={require:undefined,window:{addEventListener(){},devicePixelRatio:1},innerWidth:1200,
   console,document:{querySelector:elt,querySelectorAll:()=>[1,2,3,4].map(i=>elt('icon'+i)),createElement:elt,addEventListener(){},documentElement:{style:{setProperty(){}}}},
   TextEncoder,TextDecoder,Blob,URL,cancelAnimationFrame(){},requestAnimationFrame(){},matchMedia:()=>({matches:true}),
   scrollTo(){},setTimeout(){},clearTimeout(){},ok:assert.ok,eq:assert.equal};
vm.createContext(box);vm.runInContext(code,box);
const test=x=>vm.runInContext(x,box);
test(`
ok(app.innerHTML.includes('Load a program'));
for(let i=0;i<4;i++){
 act('pick',String(i)); act('enter');
 const p=sessions[i].program;
 const first=p.branches[0],child=p.branches[2],other=p.branches[1];
 ok(!app.innerHTML.includes(p.transfer.why));
 eq(tree(p.branches).map(x=>x.id).join(','), (child.parent===first.id ? [first,child,other] : [first,other,child]).map(x=>x.id).join(','));
 for (const b of [...tree(p.branches),p.transfer]) {
   eq(focus,b.id); ok(!app.innerHTML.includes(b.why));act('answer',String(b.answer));
   ok(app.innerHTML.includes(esc(b.why)));
   const next=app.innerHTML.match(/data-op="go" data-arg="([^"]+)">(?:Next branch|Try the transfer|Review session)/);
   ok(!!next);act('go',next[1]);
 }
 eq(focus,'summary');ok(app.innerHTML.includes('3 / 3'));act('go',child.id);act('rewind',child.parent===first.id?'1':'2');
 eq(focus,child.id);eq(sessions.at(-1).events.length,child.parent===first.id?1:2);eq(sessions[i].events.length,4);
}
act('lab'); act('move','149');
ok($('#metrics').innerHTML.includes('482.2'));eq(labWork().paths.length,4);
act('labwork');ok(dialog.open);act('close');
act('work');act('workpath','b3');ok(app.innerHTML.includes('The silent failures')===true);
act('brief','b3');ok(dialog.innerHTML.includes('parallax-phi-branch'));ok(!dialog.innerHTML.includes('163 of 210'));act('close');
act('compare');ok(dialog.innerHTML.includes('e0a-canary (2 paths)'));act('close');
act('add','b2');ok(dialog.innerHTML.includes('Scope ID'));act('close');act('save');
act('deck');ok(dialog.innerHTML.includes('ΦCartridge'));act('close');
act('author');act('edit');ok(dialog.innerHTML.includes('Program editor'));act('close');
act('new');ok(dialog.innerHTML.includes('Claim or question'));act('close');
innerWidth=375;act('pick',0);act('go','shared');act('workpath','b1');
const alt={...demo,paths:[demo.paths[0],{...demo.paths[1],id:'b3'}]};
eq(W.add(alt,demo.paths[1]).paths.at(-1).id,'b4');
const untrusted=JSON.parse(JSON.stringify(demo));untrusted.mission='<img src=x onerror=alert(1)>';work=W.validate(untrusted);act('work');
ok(!app.innerHTML.includes('<img'));ok(app.innerHTML.includes('&lt;img'));
`);
assert.equal(saved,'phi-workbench.json');assert.ok(painted>100);
console.log('Controller unit checks passed with in-memory element stand-ins. Four rooms, route order, no premature keys, answers, forks, comparison, experiment, editor, handoff, export names, text escaping.');
test(`
work=demo;act('workpath','b1');act('teach','b1');ok(dialog.innerHTML.includes('parallax-phi-cartridge'));act('close');
act('compare');act('merge','0');ok(dialog.innerHTML.includes('parallax-phi-confluence'));ok(dialog.innerHTML.includes('163 of 210'));ok(!dialog.innerHTML.includes('Precommit selection'));act('close');
act('notes');ok(dialog.innerHTML.includes('29265856'));act('close');
const simple=W.validate({format:'phi.work/1',mission:'Does it fit?',baseline:'We have two reports',paths:[]});
const w1=W.add(simple,{parent:'root',title:'Warm',change:'Use value 1',lens:'parallax-phi-prism',result:'Supports the claim',origins:['meter'],stance:'support',world:'base',caveat:''});
const w2=W.add(w1,{parent:'root',title:'Cold',change:'Check actual reading',lens:'parallax-adversary-of-record',result:'Challenges the claim',origins:['meter'],stance:'challenge',world:'base',caveat:''});
eq(W.compare(w2)[0].conflict,true);eq(W.compare(w2)[0].overlap.length,1);
ok(!W.brief(w2,'b1').includes('Check actual reading'));eq(w1.paths.length,1);
for(const d of [{parent:'b3'},{parent:'b2'},{origins:['meter','meter']},{stance:'guess'},{world:'<x>'},{lens:'x'},{id:'b1'},{result:''}]){
 const bad=JSON.parse(JSON.stringify(w2));Object.assign(bad.paths[1],d);let failed=false;try{W.validate(bad)}catch{failed=true}ok(failed)
}
for(let k=0;k<=298;k++){
  const q=allocation(labData,k);eq(q.units,4916);eq(q.total,720);
  const expected=[464+k*(100/298-90/422),144+k*(12/298-29/422),112+k*(119/422-112/298)];
  q.now.forEach((v,i)=>ok(Math.abs(v-expected[i])<1e-8));
}
`);
console.log('Handoffs, conflict, malformed workspaces and all 299 allocation settings passed.')
