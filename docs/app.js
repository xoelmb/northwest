"use strict";
(() => {
const D=window.NORTHWEST;
const el=id=>document.getElementById(id);
const make=(tag,cls,text)=>{const n=document.createElement(tag);if(cls)n.className=cls;if(text!==undefined)n.textContent=text;return n};
const norm=s=>String(s??"").normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase();
const byId=new Map([...D.person,...D.style,...D.source].map(x=>[x.id,x]));
const works=new Map(D.work.map(w=>[w.id,w]));
const imageByWork=new Map();
for(const im of D.image){if(!imageByWork.has(im.work_id))imageByWork.set(im.work_id,im);}
const periods=[
["Neolithic","Neolítico"],["Prehistoric rock art (undated)","Arte rupestre prehistórica (sen data precisa)"],["Bronze Age","Idade do Bronce"],["Iron Age","Idade do Ferro"],["Roman / late antiquity (broad research grouping)","Gallaecia romana / Antigüidade tardía"],
["Early medieval","Alta Idade Media"],["Medieval","Idade Media"],["Gothic","Gótico"],["Late medieval / early modern","Transición medieval / moderna"],["Renaissance","Renacemento"],["Early modern","Idade Moderna"],
["Nineteenth century","Século XIX"],["Early twentieth century","Comezos do século XX"],["Mid twentieth century","Mediados do século XX"],["Late twentieth century","Finais do século XX"],["Contemporary","Século XXI"],["Contemporary / date unknown","Contemporáneo, sen data precisa"],["Vernacular / cross-period","Tradicións transversais"],["Undated","Sen datación"] ];
const pm=new Map(periods);
const periodLabel=p=>pm.get(p)||p||"Sen clasificación";
const rank=p=>{const i=periods.findIndex(x=>x[0]===p);return i<0?periods.length:i};
const date=n=>n<0?Math.abs(n)+" a.C.":String(n);
function dateLabel(w){let a=w.start_year,b=w.end_year;if(a==null&&b==null)return "Data non determinada";let t=a==null?"Ata "+date(b):b==null?( /start year/i.test(w.date_precision||"")?"Desde "+date(a):date(a)):a===b?date(a):date(a)+"–"+date(b);return /circa|presumed|approximate/i.test(w.date_precision||"")?"c. "+t:t}
const creator=w=>(w.related_ids||[]).filter(id=>id.startsWith("person:")).map(id=>byId.get(id)?.name).filter(Boolean).join(" · ")||"Autoría non identificada";
const tags=w=>(w.related_ids||[]).filter(x=>x.startsWith("style:")).map(id=>byId.get(id)).filter(Boolean);
const discipline=w=>{let s=norm((w.discipline||"")+" "+(w.medium||""));if(/mural painting|fresco/.test(s))return"Pintura mural";if(/rock engraving|rock art/.test(s))return"Arte rupestre";if(/manuscript/.test(s))return"Manuscritos";if(/textile|traditional clothing/.test(s))return"Téxtil e indumentaria";if(/instrument design|musical instrument/.test(s))return"Instrumentos";if(/video art/.test(s))return"Vídeo";if(/installation/.test(s))return"Instalación";if(/photograph/.test(s))return"Fotografía";if(/drawing|coloured pencil|print|engraving|graphic design|poster/.test(s))return"Artes gráficas";if(/painting|watercolour|tempera|oil on/.test(s))return"Pintura";if(/architecture|building/.test(s))return"Arquitectura";if(/sculpture/.test(s))return"Escultura";if(/ceramic|goldwork|basket|craft/.test(s))return"Artesanía e deseño";return"Outras disciplinas"};
function link(url,label){const a=make("a","",label);if(/^https:\/\//.test(url||"")){a.href=url;a.target="_blank";a.rel="noopener noreferrer"}return a}
function picture(im,hero=false){const fig=make("figure"),img=make("img");img.alt=im.alt||im.name;img.loading=hero?"eager":"lazy";img.decoding="async";img.referrerPolicy="no-referrer";img.src=im.asset_url;
img.addEventListener("error",()=>{img.replaceWith(make("div","image-error","Imaxe temporalmente non dispoñible. Consulta a fonte."))},{once:true});fig.append(img);const credit=make("figcaption",hero?"":"image-credit");credit.append(make("span","",im.attribution+" · "),link(im.license_url,im.license_label||"Licenza"),document.createTextNode(" · "),link(im.url,"Fonte da imaxe"));fig.append(credit);return fig;}
function stat(n,label){const a=make("div","stat");a.append(make("strong","",String(n)),make("span","",label));return a}
el("stats").append(stat(D.work.length,"obras documentadas"),stat(D.person.length,"artistas e talleres"),stat(D.image.length,"referencias visuais"));
for(const id of ["work:abanca-1542","work:commons-camilo-ano-santo-1926","work:vilar-donas-murals"]){const im=imageByWork.get(id);if(im)el("hero-art").append(picture(im,true))}
const filterIds=["search","period","discipline","artist","style","visual"];
const options=(id,arr)=>{for(const [v,t] of arr){const o=make("option","",t);o.value=v;el(id).append(o)}};
options("period",[...new Set(D.work.map(w=>w.period_label||"Undated"))].sort((a,b)=>rank(a)-rank(b)).map(v=>[v,periodLabel(v)]));
options("discipline",[...new Set(D.work.map(discipline))].sort((a,b)=>a.localeCompare(b,"gl")).map(v=>[v,v]));
options("style",D.style.filter(s=>D.work.some(w=>(w.related_ids||[]).includes(s.id))).sort((a,b)=>a.name.localeCompare(b.name,"gl")).map(s=>[s.id,s.name]));
options("artist",D.person.filter(p=>D.work.some(w=>(w.related_ids||[]).includes(p.id))).sort((a,b)=>a.name.localeCompare(b.name,"gl")).map(p=>[p.id,p.name]));
const dlg=el("detail");let focusReturn=null;let listMode=false;let galleryMode=false;
function card(w){const article=make("article","work");let im=imageByWork.get(w.id);if(im)article.append(picture(im));const body=make("div","work-body");const button=make("button","",w.name);button.type="button";button.addEventListener("click",()=>show(w,button));body.append(button,make("p","meta",creator(w)),make("p","meta",dateLabel(w)+" · "+discipline(w)));const tagbox=make("div");for(const t of tags(w))tagbox.append(make("span","tag",t.name));if(tagbox.childElementCount)body.append(tagbox);if(!im)body.append(make("p","noimage","Ficha documental · imaxe pendente"));article.append(body);return article}
function addField(dl,name,val){if(val){dl.append(make("dt","",name),make("dd","",val))}}
function show(w,trigger){focusReturn=trigger||document.activeElement;const c=make("div","detail-content");const title=make("h2","",w.name);title.id="detail-title";c.append(make("p","eyebrow",periodLabel(w.period_label)+" / "+discipline(w)),title,make("p","meta",creator(w)+" · "+dateLabel(w)));const im=imageByWork.get(w.id);if(im)c.append(picture(im));else c.append(make("p","noimage","Imaxe non dispoñible con dereitos comprobados; consulta as fontes."));
if(w.description)c.append(make("p","",w.description));const dl=make("dl");addField(dl,"Técnica",w.medium);addField(dl,"Datación",dateLabel(w));addField(dl,"Precisión",w.date_precision);addField(dl,"Lugar",w.location_label);addField(dl,"Colección",w.institution);addField(dl,"Inventario",w.inventory);addField(dl,"Estilo",tags(w).map(t=>t.name).join(" · "));addField(dl,"Notas", [w.date_note,w.attribution_note].filter(Boolean).join(" · "));addField(dl,"Atribución",w.creator_attribution);addField(dl,"Estado editorial",w.editorial_status==="human_reviewed"?"Revisión humana":"Borrador documentado");c.append(dl,make("h3","","Fontes"));const ul=make("ul");for(const id of w.source_ids||[]){const s=byId.get(id);if(!s)continue;const li=make("li");li.append(link(s.url,s.name||"Fonte"),document.createTextNode(s.institution?" — "+s.institution:""));ul.append(li)}c.append(ul);
el("detail-body").replaceChildren(c);if(!dlg.open)dlg.showModal();el("close").focus();history.replaceState(null,"","#"+encodeURIComponent(w.id))}
el("close").addEventListener("click",()=>dlg.close());dlg.addEventListener("close",()=>{if(location.hash.startsWith("#work%3A"))history.replaceState(null,"","#mural");focusReturn?.focus?.()});dlg.addEventListener("click",e=>{if(e.target===dlg)dlg.close()});
function render(){const q=norm(el("search").value).trim(),p=el("period").value,di=el("discipline").value,s=el("style").value,ar=el("artist").value,vis=el("visual").checked;
const filtered=D.work.filter(w=>(!q||norm([w.name,creator(w),w.medium,w.location_label,w.institution,periodLabel(w.period_label),...tags(w).map(x=>x.name)].join(" ")).includes(q))&&(!p||w.period_label===p)&&(!di||discipline(w)===di)&&(!s||(w.related_ids||[]).includes(s))&&(!ar||(w.related_ids||[]).includes(ar))&&(!(vis||galleryMode)||imageByWork.has(w.id)));
const groups=new Map();for(const w of filtered){const key=w.period_label||"Undated";if(!groups.has(key))groups.set(key,[]);groups.get(key).push(w)}
const fragment=document.createDocumentFragment(),navi=document.createDocumentFragment();
for(const [p,ws] of [...groups.entries()].sort((a,b)=>rank(a[0])-rank(b[0])||a[0].localeCompare(b[0]))){const section=make("section","period-block");const slug="period-"+rank(p)+"-"+norm(p).replace(/[^a-z0-9]+/g,"-");section.id=slug;const nav=make("a","",periodLabel(p)+" · "+ws.length);nav.href="#"+slug;navi.append(nav);const h=make("div","period-title");h.append(make("h3","",periodLabel(p)),make("span","",ws.length+" rexistros"));section.append(h);const g=make("div","works-grid");ws.sort((a,b)=>(a.start_year??Infinity)-(b.start_year??Infinity)||a.name.localeCompare(b.name,"gl"));for(const w of ws)g.append(card(w));section.append(g);fragment.append(section)}
el("works").replaceChildren(fragment);el("works").classList.toggle("list-view",listMode);el("works").classList.toggle("gallery-view",galleryMode);el("period-nav").replaceChildren(navi);el("count").textContent=filtered.length+" de "+D.work.length+" obras · "+filtered.filter(w=>imageByWork.has(w.id)).length+" con referencia visual";el("empty").hidden=filtered.length!==0;}
for(const id of filterIds)el(id).addEventListener(id==="search"?"input":"change",render);
el("reset").addEventListener("click",()=>{for(const id of filterIds){const n=el(id);if(n.type==="checkbox")n.checked=false;else n.value=""}render();el("search").focus()});
function setMode(mode){listMode=mode==="list";galleryMode=mode==="gallery";for(const id of ["gallery","grid","list"])el(id).setAttribute("aria-pressed",String(id===mode));el("size-panel").hidden=listMode;render()}
for(const mode of ["gallery","grid","list"])el(mode).addEventListener("click",()=>setMode(mode));el("explore-visual").addEventListener("click",()=>setMode("gallery"));el("explore-all").addEventListener("click",()=>{el("visual").checked=false;setMode("grid")});function resize(){const v=Number(el("tile-size").value);el("works").style.setProperty("--tile-size",v+"px");el("size-label").textContent=v<=220?"Pequeno":v>=340?"Grande":"Mediano"}el("tile-size").addEventListener("input",resize);resize();render();
try{const id=decodeURIComponent(location.hash.slice(1));if(works.has(id))show(works.get(id),null)}catch(_){}
})();
