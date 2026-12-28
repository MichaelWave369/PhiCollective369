/* Home adapter: explicit preview routing and untrusted, editable review packets. */
const HomeBridge = ((R,C,W)=>{
  const requireOk=(x,msg)=>{if(!x)throw Error(msg)};
  const bytes=x=>new TextEncoder().encode(JSON.stringify(x)).length;
  function validate(p){
    const keys='schema authority classification surface_id room_id desk_id payload'.split(' ');
    requireOk(p&&typeof p==='object'&&!Array.isArray(p)&&Object.keys(p).length===keys.length&&keys.every(k=>Object.hasOwn(p,k)), 'Unknown or missing review fields');
    requireOk(p.schema==='phi.home.construct.review/1'&&p.authority==='NONE'&&p.classification==='UNVERIFIED_LOCAL_REVIEW','Unsupported review contract or authority');
    const surface=R.surfaces.find(s=>s.id===p.surface_id);
    requireOk(surface&&surface.room_id===p.room_id,'Unknown or mismatched room surface');
    requireOk(R.review_desks.some(d=>d.id===p.desk_id),'Unknown review desk');
    requireOk(p.payload&&['phi.session/1','phi.work/1'].includes(p.payload.format),'Expected session or workspace');
    if(p.payload.format==='phi.session/1')C.replay(p.payload);else W.validate(p.payload);
    requireOk(bytes(p)<=262144,'Review packet exceeds 256 KiB');
    return p;
  }
  function packet(surfaceId,deskId,data){
    const surface=R.surfaces.find(s=>s.id===surfaceId);
    return validate(JSON.parse(JSON.stringify({schema:'phi.home.construct.review/1',authority:'NONE',classification:'UNVERIFIED_LOCAL_REVIEW',surface_id:surfaceId,room_id:surface?.room_id,desk_id:deskId,payload:data})));
  }
  function summary(p){
    validate(p);
    if(p.payload.format==='phi.session/1'){
      const r=C.replay(p.payload),n=p.payload.program.branches.length;
      return {title:p.payload.program.title,detail:r.history.length+' / '+(n+1)+' choices recorded; '+r.practiceCorrect+' / '+n+' practice correct; transfer '+(r.transferCorrect===null?'not attempted':r.transferCorrect?'correct':'incorrect')+'. Editable practice record, not certification.'};
    }
    const groups=W.compare(p.payload);
    return {title:p.payload.mission,detail:p.payload.paths.length+' branches · '+groups.length+' scopes · '+groups.filter(g=>g.conflict).length+' with opposing findings · '+groups.reduce((n,g)=>n+g.untraced.length,0)+' untraced paths. Claims not independently verified.'};
  }
  return {validate,packet,summary};
})(HOME_REGISTRY,C,W);
(()=>{
  const R=HOME_REGISTRY,B=HomeBridge,byId=id=>document.getElementById(id);
  const el={room:byId('home-room'),desk:byId('home-desk'),status:byId('home-status'),open:byId('home-open'),stage:byId('home-stage'),review:byId('home-review'),read:byId('home-read'),file:byId('home-packet-file')};
  let surfaceId='office-preview',staged=null,stagedImported=false;
  const activeSurface=()=>R.surfaces.find(s=>s.id===surfaceId);
  function note(s){el.status.textContent=s}
  function options(el,rows){for(const row of rows){const opt=document.createElement('option');opt.value=row.id;opt.textContent=row.label;el.append(opt)}}
  options(el.room,R.surfaces);options(el.desk,R.review_desks);
  function selectedPayload(){return screen==='lab'?labWork():screen==='work'?work:sessions[current]}
  function download(data,name){
    const blob=new Blob([JSON.stringify(data)],{type:'application/json'});
    const href=URL.createObjectURL(blob),a=document.createElement('a');a.href=href;a.download=name+'.json';a.click();setTimeout(()=>URL.revokeObjectURL(href),3000);
  }
  function viewPacket(p,imported=false){
    const s=B.summary(p),surface=R.surfaces.find(x=>x.id===p.surface_id),desk=R.review_desks.find(d=>d.id===p.desk_id);
    byId('home-review-title').textContent=s.title;
    byId('home-review-description').textContent=s.detail;
    byId('home-review-context').textContent='Review location: '+surface.label+' · Destination: '+desk.label;
    byId('home-review-warning').textContent=(imported?'Imported, structurally checked. ':'Local snapshot. ')+'Unverified, editable record. No execution, pay, promotion or approval authority.';
    const d=byId('home-review-dialog');if(!d.open)d.showModal();
  }
  el.open.onclick=()=>{
    const s=R.surfaces.find(x=>x.id===el.room.value);
    try{
      if(s.route==='lab')experiment();
      else if(s.route==='work')workbench();
      else {
        if(s.program){
          const i=sessions.findIndex(x=>x.program.id===s.program);
          if(i<0)throw Error('Recommended program unavailable');
          current=i;
        }
        home();
      }
      surfaceId=s.id;note('Active surface: '+s.label+' · shared Construct state');
    }catch(e){note(e.message)}
  };
  el.stage.onclick=()=>{
    try{staged=B.packet(surfaceId,el.desk.value,selectedPayload());stagedImported=false;viewPacket(staged)}
    catch(e){note('Not staged: '+e.message)}
  };
  el.review.onclick=()=>{if(staged)viewPacket(staged,stagedImported);else note('No packet staged. Choose Stage review.');};
  el.read.onclick=()=>el.file.click();
  el.file.onchange=async e=>{
    const f=e.target.files[0]; e.target.value='';
    if(!f)return;
    try{
      if(f.size>262144)throw Error('Review packet exceeds 256 KiB');
      const p=B.validate(JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(await f.arrayBuffer())));
      staged=p;stagedImported=true;viewPacket(p,true);note('Review packet inspected. Construct state unchanged.');
    }catch(err){note('Packet rejected: '+err.message.slice(0,170))}
  };
  byId('home-review-download').onclick=()=>{if(staged)download(staged,'phi-office-review')};
  byId('home-payload-download').onclick=()=>{if(staged)download(staged.payload,staged.payload.format==='phi.session/1'?'phi-session':'phi-workbench')};
  byId('home-review-close').onclick=()=>byId('home-review-dialog').close();
  note('Active surface: '+activeSurface().label+' · shared Construct state');
})();
