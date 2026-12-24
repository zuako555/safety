// ===== სერვერთან კავშირი =====
let ME=null,CS=[],ROLE='',SEQ=0,SN={},VR={},CV=0,CSN='',LOST=null,TP={},MY=null,TOK='',busy=false,again=false,timer=0;
const RN={admin:'კომპანიის ადმინი',spec:'უსაფრთხოების სპეციალისტი',worker:'თანამშრომელი',support:'დახმარება: მხოლოდ ნახვა'};
const api=async(a,x={})=>{let r;try{r=await fetch('api.php',{method:'POST',headers:{'Content-Type':'application/json','X-App':'1'},body:JSON.stringify({a,...x})})}catch{throw Object.assign(Error('კავშირი არ არის. შეამოწმე ინტერნეტი.'),{code:0})}const j=await r.json().catch(()=>({err:'სერვერის შეცდომა.'}));if(!r.ok)throw Object.assign(Error(j.err||'შეცდომა'),{code:r.status});return j};
const CK=['n','code','adr','tel','act','dir','spec','sect','cnt','rev','hide','test'],cdat=c=>JSON.stringify(Object.fromEntries(CK.map(k=>[k,c[k]??(k==='hide'||k==='test'?{}:'')])));
const net=(t,b)=>{$('net').textContent=t;$('net').className=b?'nb':''};
const setRec=(id,v,d)=>{const i=D.recs.findIndex(r=>r.id===id);VR[id]=v;if(!d){if(i>=0)D.recs.splice(i,1);delete SN[id];return}SN[id]=JSON.stringify(d);if(i>=0)D.recs[i]=d;else D.recs.push(d)};
const setCo=c=>{const i=D.cos.findIndex(x=>x.id===c.id);if(i>=0)D.cos[i]=c;else D.cos=[c];CV=c.ver;CSN=cdat(c)};
const changed=()=>{const m=new Map;for(const r of D.recs)if(r.co===D.cur){const j=JSON.stringify(r);if(SN[r.id]!==j)m.set(r.id,j)}return m};
const pending=()=>!!D.cur&&['admin','spec'].includes(ROLE)&&(changed().size>0||cdat(co())!==CSN||Object.keys(SN).some(i=>!rec(i)));
async function push(){if(!D.cur||!['admin','spec'].includes(ROLE))return;if(busy){again=true;return}busy=true;again=false;const cid=D.cur;try{for(let g=0;g<50;g++){
const all=[...changed()].slice(0,150),ids=new Set(D.recs.map(r=>r.id)),del=Object.keys(SN).filter(i=>!ids.has(i)),cj=cdat(co());if(!all.length&&!del.length&&cj===CSN)break;net('ინახება…');
const r=await api('push',{co:cid,recs:all.map(([i,j])=>({v:VR[i]||0,d:JSON.parse(j)})),del,...(cj!==CSN?{c:JSON.parse(cj),cv:CV}:{}),dues:dues().map(x=>[isoD(x.d),x.t])});if(D.cur!==cid)return;
for(const[i,j]of all)if(r.v[i]){VR[i]=r.v[i];SN[i]=j}for(const i of del)delete SN[i];
for(const c of r.conf){const m=rec(c.id);if(m&&!LOST)LOST={m:m.m,id:c.id,r:JSON.parse(JSON.stringify(m))};setRec(c.id,c.v,c.d)}
if(r.cc){setCo({...r.cc});say('კომპანიის მონაცემები სხვამ შეცვალა. მისი ვერსია ჩაიტვირთა, გაიმეორე შენი ცვლილება.',7e3)}else if(cj!==CSN){CSN=cj;CV=r.cv}
if(r.conf.length){draw();say(`ეს ჩანაწერი ამასობაში სხვამ შეცვალა და მისი ვერსია ჩაიტვირთა. ${B('mine','ჩემი ვარიანტის გახსნა')}`,2e4)}
if(r.prev===SEQ)SEQ=r.seq;else await pull()}net('')}catch(e){if(e.code===401)relog();else if(!e.code||e.code>=500||e.code===429){net('არ არის შენახული',1);clearTimeout(timer);timer=setTimeout(push,15e3)}else{net('');const m=e.message;await loadCo(cid).catch(()=>{});draw();say('არ შეინახა: '+esc(m),9e3)}}finally{busy=false;if(again)push()}}
const save=()=>{clearTimeout(timer);timer=setTimeout(push,150);return Promise.resolve()};
async function pull(){const id=D.cur,r=await api('pull',{co:id,since:SEQ});if(D.cur!==id)return 0;let n=0,ed=0;for(const x of r.recs){if(VR[x.id]===x.v)continue;const l=rec(x.id);if(l&&SN[x.id]!==JSON.stringify(l))continue;setRec(x.id,x.v,x.d);n++;if(W&&W.id===x.id)ed=1}if(r.c.ver!==CV&&cdat(co())===CSN){setCo(r.c);n++}SEQ=r.seq;if(ed)say('ეს ჩანაწერი ახლა სხვამაც შეცვალა. შენახვისას პროგრამა გაგაფრთხილებს.',6e3);return n}
async function loadCo(id){const c=CS.find(x=>x.id===id);D.recs=[];D.cos=[];SN={};VR={};SEQ=0;W=null;MY=null;D.cur=null;ROLE='';for(const k in urls)URL.revokeObjectURL(urls[k]);urls={};if(!c)return;if(c.status!=='on'){D.wait=c;return}D.wait=null;if(c.role==='worker'){MY=await api('my',{co:id});ROLE='worker';D.cur=id}else{const r=await api('pull',{co:id});ROLE=r.role;D.cur=id;setCo(r.c);for(const x of r.recs)if(x.d)setRec(x.id,x.v,x.d);else VR[x.id]=x.v;SEQ=r.seq;if(ROLE!=='support')mig()}try{localStorage.setItem('hse-co',id)}catch{}}
const getF=async i=>{const r=await fetch(`api.php?co=${D.cur}&f=${encodeURIComponent(i)}`);if(!r.ok)throw Error('file');return r.blob()},furl=async i=>urls[i]||(urls[i]=URL.createObjectURL(await getF(i)));
const putF=async(i,f)=>{const d=new FormData;d.append('co',D.cur);d.append('id',i);d.append('f',f,f.name||'file');let r;try{r=await fetch('api.php?up=1',{method:'POST',headers:{'X-App':'1'},body:d})}catch{throw Error('კავშირი არ არის.')}const j=await r.json().catch(()=>({err:'ფაილი ძალიან დიდია ან სერვერმა უარყო.'}));if(!r.ok)throw Error(j.err);return j};
const saving=Promise.resolve();
