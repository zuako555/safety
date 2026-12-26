// ===== ენა: ეკრანის თარგმანი. ჩანაწერები ბაზაში ყოველთვის ქართული მნიშვნელობებით ინახება, ამიტომ ენის შეცვლა მონაცემებს არ ეხება =====
const LGS={ka:'ქარ',en:'ENG',ru:'РУС'};let LG='ka';try{LG=LGS[localStorage.getItem('safety-lang')]?localStorage.getItem('safety-lang'):'ka'}catch{}
const Ge=/[ა-ჰ]/;let TD=null,TR=[];const TC=new Map;
const trNum=/\{#\}/,trRx=k=>new RegExp('^'+k.split(/(\{#?\})/).map(x=>x==='{}'?'(.+?)':x==='{#}'?'(\\d[\\d.,]*)':x.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')).join('')+'$');
const trOne=s=>{const t=TD.get(s);if(t!==undefined)return t;for(const[r,v]of TR){const m=r.exec(s);if(m){let i=1,n=0;return v.replace(/\{#?\}/g,q=>(q==='{#}'&&(n=m[i]),T(m[i++]))).replace(/~/g,n==='1'?'':'s')}}};
// ძლიერი გამყოფი: ნაწილები დამოუკიდებლად ითარგმნება; სუსტი (მძიმე): მხოლოდ მაშინ, თუ ყველა ნაწილი ცნობილია, რომ იუზერის ტექსტი არ აირიოს
const trStr=/(\s*[·•→←|+№]\s*|:\s+|:$|\.\s+|\s+[–-]\s+|\s*[()]\s*|\n|\s*\d[\d.,:%/]*\s*)/,trWk=/(,\s+|;\s+|\s*\/\s*|…|\s+(?=და სხვა$))/;
const trRun=(p,all)=>{let o='',ok=true;for(let i=0;i<p.length;){let hit;for(let j=p.length;j>i;j--){if(j===i+1&&!Ge.test(p[i]))break;const r=p.slice(i,j).join(''),c=r.trim(),t=c&&trOne(c);if(t!==undefined&&t!==''){o+=r.replace(c,()=>t);i=j;hit=1;break}}if(!hit&&!Ge.test(p[i])){o+=p[i++];continue}if(!hit){ok=false;o+=all?p[i]:trWeak(p[i]);i++}}return all&&!ok?null:o};
const trWeak=s=>{const p=s.split(trWk);return p.length<2?s:trRun(p,1)??s};
const T=s=>{if(!TD||!Ge.test(s))return s;let r=TC.get(s);if(r!==undefined)return r;const a=s.match(/^\s*/)[0],z=s.match(/\s*$/)[0],c=s.trim().replace(/\s+/g,' '),t=trOne(c);r=a+(t!==undefined?t:trRun(c.split(trStr).filter(x=>x!==''),0))+z;if(TC.size>5000)TC.clear();TC.set(s,r);return r};
const trEl=e=>{for(const a of['placeholder','aria-label','title','label','data-l','alt']){const v=e.getAttribute(a);if(v&&Ge.test(v)){const t=T(v);if(t!==v)e.setAttribute(a,t)}}},trSkip=n=>n.closest('#paper,textarea,script,style,[data-nt]');
const trTx=n=>{const p=n.parentElement;if(!p||!Ge.test(n.data)||trSkip(p))return;const t=T(n.data);if(t!==n.data){if(p.localName==='option'&&!p.hasAttribute('value'))p.setAttribute('value',p.value);n.data=t}};
const trAll=r=>{if(r.nodeType===3)return trTx(r);if(r.nodeType!==1||trSkip(r))return;trEl(r);const w=document.createTreeWalker(r,5);while(w.nextNode()){const n=w.currentNode;n.nodeType===3?trTx(n):n.closest('#paper,[data-nt]')||trEl(n)}};
const trGo=d=>{const i=LG==='en'?0:1;TD=new Map;TR=[];for(const k in d)/\{#?\}/.test(k)?TR.push([trRx(k),d[k][i],k.length]):TD.set(k,d[k][i]);TR.sort((a,b)=>b[2]-a[2]);document.documentElement.lang=LG;trAll(document.body);
new MutationObserver(l=>{for(const m of l){if(m.type==='characterData')trTx(m.target);else for(const n of m.addedNodes)trAll(n)}}).observe(document.body,{childList:true,subtree:true,characterData:true})};
const trShow=()=>{document.documentElement.classList.remove('trw')};
if(LG!=='ka'){document.documentElement.classList.add('trw');const s=document.createElement('script');s.src='lang.js?'+(document.currentScript?.src.split('?')[1]||'');s.onload=()=>{trGo(self.SAFETY_LANG);trShow()};s.onerror=trShow;document.head.append(s);setTimeout(trShow,6e3)}
$('lgs').innerHTML=Object.keys(LGS).map(k=>`<option value="${k}"${k===LG?' selected':''}>${LGS[k]}</option>`).join('');
$('lgs').addEventListener('change',async e=>{e.stopPropagation();const v=e.target.value;if(D.cur&&pending()){await push();if(pending()){e.target.value=LG;return say('ჯერ შეუნახავი ცვლილებებია. შეამოწმე ინტერნეტი.',6e3)}}try{localStorage.setItem('safety-lang',v)}catch{}location.reload()});
