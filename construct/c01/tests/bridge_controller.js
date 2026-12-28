'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict'),vm=require('node:vm');
const text=fs.readFileSync(process.argv[2],'utf8');
const scripts=[...text.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m=>m[1]);
assert.equal(scripts.length,2);
assert.ok(!/(fetch\(|XMLHttpRequest|sendBeacon|WebSocket|https?:\/\/)/.test(text));
let saved, added={}, lastForm, painted=0, exportedBlob;
const fakeGraphics=new Proxy({}, {get:(o,k)=>k==='createRadialGradient'?()=>({addColorStop(){}}):()=>{painted++}});
function elt(q){
 return added[q]??=( {classList:{toggle(){}},width:0,height:0,clientWidth:724,clientHeight:320,isConnected:true,
    getContext(){return fakeGraphics},scrollIntoView(){},select(){},showModal(){this.open=true},close(){this.open=false},
    append(v){(this.options??=[]).push(v);if(this.options.length===1)this.value=v.value},click(){saved=this.download},textContent:'',set innerHTML(value){this._html=value; if(q==='#app') lastForm=value},get innerHTML(){return this._html||''}});
}
const box={require:undefined,window:{addEventListener(){},devicePixelRatio:1},innerWidth:1200,
   console,document:{querySelector:elt,getElementById:id=>elt("#"+id),querySelectorAll:()=>[1,2,3,4].map(i=>elt('icon'+i)),createElement:tag=>tag==="option"?{}:elt(tag),addEventListener(){},documentElement:{style:{setProperty(){}}}},
   TextEncoder,TextDecoder,Blob,URL:{createObjectURL:b=>{exportedBlob=b;return "blob:mock"},revokeObjectURL(){}},cancelAnimationFrame(){},requestAnimationFrame(){},matchMedia:()=>({matches:true}),
   scrollTo(){},setTimeout(){},clearTimeout(){},ok:assert.ok,eq:assert.equal};
vm.createContext(box);for(const code of scripts)vm.runInContext(code,box);
const run=x=>vm.runInContext(x,box);
(async()=>{
run(`
eq(sessions[current].program.id,'office-handoff-v1');
eq(HOME_REGISTRY.surfaces.length,8);
eq(HOME_REGISTRY.office_surface.provisional,true);
eq(HOME_REGISTRY.runtime_endpoint,null);
ok(Object.values(HOME_REGISTRY.permissions).every(x=>!x));
eq(new Set(HOME_REGISTRY.surfaces.map(x=>x.room_id)).size,7);
const el=id=>document.getElementById(id);
const route=id=>{el('home-room').value=id;el('home-open').onclick();ok(el('home-status').textContent.includes('shared Construct state'))};
route('office-preview');act('enter');
for(const b of [...tree(sessions[current].program.branches),sessions[current].program.transfer]){
 act('answer',String(b.answer));const next=app.innerHTML.match(/data-op="go" data-arg="([^"]+)">(?:Next branch|Try the transfer|Review session)/);ok(next);act('go',next[1]);
}
eq(C.replay(sessions[current]).complete,true);eq(C.replay(sessions[current]).practiceCorrect,3);eq(C.replay(sessions[current]).transferCorrect,true);
route('parallax');act('enter');act('answer','0');eq(sessions[current].events.length,1);
for(const id of HOME_REGISTRY.surfaces.map(x=>x.id))route(id);
route('parallax');eq(sessions[current].events.length,1);
el('home-desk').value='desk-academy';el('home-stage').onclick();
ok(el('home-review-dialog').open);ok(el('home-review-description').textContent.includes('1 / 4 choices'));
el('home-review-download').onclick();
`);
const original=JSON.parse(await exportedBlob.text());assert.equal(saved,'phi-office-review.json');assert.equal(original.room_id,'14');assert.equal(original.authority,'NONE');
box.original=original;
run(`
el('home-review-close').onclick();
for(const patch of [{authority:'EXECUTE'},{room_id:'37'},{desk_id:'admin'},{schema:'v2'},{cmd:'run'},{classification:'VERIFIED'},{payload:{...original.payload,events:[{id:'transfer',choice:0}]}}]){
 let bad=false;try{HomeBridge.validate({...original,...patch})}catch{bad=true}ok(bad);
}
const s=HomeBridge.packet('parallax','desk-academy',sessions[current]);
sessions[current]=C.act(sessions[current],C.replay(sessions[current]).open[0],1);
eq(s.payload.events.length,1);eq(sessions[current].events.length,2);
route('forge');el('home-desk').value='round-table';el('home-stage').onclick();ok(el('home-review-description').textContent.includes('branches'));el('home-review-close').onclick();
route('think-tank');el('home-stage').onclick();ok(el('home-review-description').textContent.includes('branches'));el('home-review-close').onclick();
`);
const fileFor=x=>{const b=new TextEncoder().encode(JSON.stringify(x));return {size:b.length,arrayBuffer:async()=>b.buffer}};
box.file=fileFor(original);await run("el('home-packet-file').onchange({target:{files:[file],value:'x'}})");
run("ok(el('home-review-warning').textContent.includes('Imported'));el('home-review-close').onclick();el('home-review').onclick();ok(el('home-review-warning').textContent.includes('Imported'));el('home-payload-download').onclick();el('home-review-close').onclick();");
assert.deepEqual(JSON.parse(await exportedBlob.text()),original.payload);
box.file=fileFor({...original,authority:'EXECUTE'});await run("el('home-packet-file').onchange({target:{files:[file],value:'x'}})");run("ok(el('home-status').textContent.startsWith('Packet rejected'));ok(!el('home-review-dialog').open)");
box.file={size:262145};await run("el('home-packet-file').onchange({target:{files:[file],value:'x'}})");run("ok(el('home-status').textContent.includes('exceeds 256 KiB'))");
console.log('PASS: JS controller with DOM stand-ins; eight routes, office lesson complete, shared state, immutable staging snapshot, session/work/lab packets, explicit export and import, seven malformed records, oversized file rejection and raw extraction.');
})().catch(e=>{console.error(e);process.exitCode=1});
