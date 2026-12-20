import {scanURL,citation,exportCSV,validPart} from './model.mjs?v=folio';
const $=s=>document.querySelector(s),NS='coolcode:addresschronicle:evidence';
const state={catalogue:null,loaded:new Set(),rows:[],shown:20,saved:[],savedView:false,request:0,busy:false,last:null,volume:null};
try{const list=JSON.parse(localStorage.getItem(NS)||'[]');if(Array.isArray(list))state.saved=list.filter(h=>{try{return typeof h.snippet==='string'&&h.snippet.length<=650&&!!scanURL(h);}catch{return false;}}).slice(0,200);}catch{}
function el(tag,text,cls){const n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(cls)n.className=cls;return n;}
function option(value,text){const n=el('option',text);n.value=value;return n;}
function link(text,url){const a=el('a',text);a.href=url;a.target='_blank';a.rel='noopener noreferrer';return a;}
function savedCount(){$('#show-saved').textContent=`Saved evidence (${state.saved.length})`;}
function persist(){try{localStorage.setItem(NS,JSON.stringify(state.saved));$('#save-status').textContent=`${state.saved.length} excerpts saved in this browser.`;}catch{$('#save-status').textContent='Storage unavailable. Saved evidence will last for this visit only.';}savedCount();}
function card(hit){
  const box=el('article',undefined,'card');
  const page=hit.printed_page?'printed page '+hit.printed_page+' · ':'';
  box.append(el('p',hit.city+' collection · '+hit.year+' · '+page+'scan '+(hit.reader_index+1),'meta'),el('h3',hit.title));
  const snippet=el('div',undefined,'snippet');
  const excerpt=el('p',hit.snippet);
  snippet.append(excerpt);
  if(!state.savedView && (hit.before || hit.after)){
    const before=el('p',hit.before,'neighbours');
    const after=el('p',hit.after,'neighbours');
    const toggle=el('button','Read neighbouring lines','context-switch');
    toggle.setAttribute('aria-expanded','false');
    before.hidden=after.hidden=true;
    snippet.prepend(before);
    snippet.append(after,toggle);
    toggle.onclick=()=>{
      const open=toggle.getAttribute('aria-expanded')==='true';
      toggle.setAttribute('aria-expanded',String(!open));
      toggle.textContent=open?'Read neighbouring lines':'Hide neighbouring lines';
      before.hidden=after.hidden=open;
    };
  }
  box.append(snippet,el('p',hit.scope,'scope'));
  const links=el('div',undefined,'links');
  links.append(link('Open original scan',scanURL(hit)));
  const copy=el('button','Copy citation','secondary');
  copy.onclick=async()=>{
    try{await navigator.clipboard.writeText(citation(hit));copy.textContent='Citation copied';}
    catch{$('#save-status').textContent='Clipboard is unavailable. Use Export results to keep the citations.';}
  };
  links.append(copy);
  const save=el('button',undefined,'secondary');
  function label(){
    const on=state.saved.some(h=>h.id===hit.id);
    save.textContent=on?'Remove saved':'Save evidence';
    save.setAttribute('aria-pressed',String(on));
  }
  label();
  save.onclick=()=>{
    const on=state.saved.some(h=>h.id===hit.id);
    if(on)state.saved=state.saved.filter(h=>h.id!==hit.id);
    else if(state.saved.length<200){
      // Surrounding lines are temporary reading context, separate from the evidence.
      const {before,after,...evidence}=hit;
      state.saved.push(evidence);
    }else{$('#save-status').textContent='The saved list holds 200 excerpts. Export it before clearing space.';return;}
    persist();
    label();
    if(state.savedView)showSaved();
  };
  links.append(save);
  box.append(links);
  return box;
}
function activeRows(){
  if(state.savedView)return state.saved;
  return state.volume?state.rows.filter(h=>h.volume_id===state.volume):state.rows;
}
function timeline(){
  const tabs=$('#timeline');
  tabs.replaceChildren();
  const grouped=new Map();
  for(const h of state.rows){
    if(!grouped.has(h.volume_id))grouped.set(h.volume_id,{year:h.year,city:h.city,count:0});
    grouped.get(h.volume_id).count++;
  }
  if(grouped.size<2)return;
  const add=(id,label,count)=>{
    const b=el('button',label+' · '+count,'year');
    b.type='button';
    b.dataset.edition=id||'all';
    b.setAttribute('aria-pressed',String(state.volume===id));
    b.onclick=()=>{
      state.volume=id;
      state.shown=20;
      for(const other of tabs.querySelectorAll('button'))other.setAttribute('aria-pressed',String(other===b));
      render();
    };
    tabs.append(b);
  };
  tabs.append(el('span','Filter excerpts','small'));
  add(null,'All',state.rows.length);
  for(const [id,v] of grouped)add(id,v.city+' '+v.year,v.count);
}
function render(){
  const rows=activeRows();
  $('#show-saved').hidden=state.savedView;
  $('#back-results').hidden=!state.savedView || !state.last;
  $('#edit-search').hidden=false;
  $('#timeline').hidden=state.savedView;
  if(state.savedView){
    $('#results-title').textContent='Your saved evidence';
    $('#result-note').textContent='Saved excerpts keep their original edition and source links, even if the current collection changes.';
  }else{
    $('#results-title').textContent='Results for “'+state.last.query+'”';
    const shown=state.last.truncated?' · first '+state.rows.length+' returned. Narrow the search to check more editions.':'.';
    const subset=state.volume?' Showing '+rows.length+' from '+rows[0].city+' '+rows[0].year+'.':'';
    $('#result-note').textContent=state.last.total.toLocaleString()+' matching excerpts'+shown+subset+
      ' Matches span up to three adjacent OCR lines. Confirm the original page before drawing conclusions.';
  }
  $('#results').replaceChildren(...rows.slice(0,state.shown).map(card));
  if(!rows.length)$('#results').append(el('p',state.savedView?'No evidence saved yet. Search a directory and save an excerpt.':'No nearby text match found in the selected editions. Try the street name alone, a shorter spelling or another edition. OCR errors and gaps are common.','empty'));
  $('#export').disabled=!rows.length;
  $('#more').hidden=rows.length<=state.shown;
}
function showSaved(){
  state.savedView=true;
  render();
}
function editSearch(){
  $('#search-form').scrollIntoView({block:'start'});
  $('#query').focus({preventScroll:true});
  $('#query').select();
}
$('#edit-search').onclick=editSearch;
$('#back-results').onclick=()=>{
  state.savedView=false;
  render();
  $('#results-title').focus();
};
function updateEditions(){if(!state.catalogue)return;const city=$('#city').value;$('#edition').replaceChildren(option('all','All available editions'),...state.catalogue.volumes.filter(v=>city==='all'||v.city===city).sort((a,b)=>a.year-b.year).map(v=>option(v.id,`${v.year} · ${v.title}`)));}
function setBusy(on){state.busy=on;for(const s of ['#edit-search','#show-saved','#back-results','#search-button','#city','#edition','#mode','#query','#surrounding'])$(s).disabled=on;}
let worker;try{worker=new Worker(new URL('./search-worker.mjs?v=folio',import.meta.url),{type:'module'});}catch{$('#status').textContent='This browser cannot start the local search worker. Try a current browser.';}
worker?.addEventListener('message',event=>{
  const d=event.data;
  if(d.request!==state.request)return;
  setBusy(false);
  if(d.type==='error'){$('#result-note').textContent=d.message;return;}
  state.rows=d.hits;
  state.savedView=false;
  state.volume=null;
  state.shown=20;
  state.last={query:$('#query').value.trim(),total:d.total,truncated:d.truncated};
  timeline();
  render();
  $('#results-title').focus({preventScroll:true});
  $('#results-title').scrollIntoView({block:'start'});
});
worker?.addEventListener('error',()=>{setBusy(false);$('#result-note').textContent='The local search could not run. Reload the page and try a smaller collection.';});
async function loadVolume(volume){if(state.loaded.has(volume.id))return;const pages=[];const parts=volume.index_parts;if(!Array.isArray(parts)||!parts.length)throw new Error('This edition has no validated search index.');for(let start=0;start<parts.length;start+=2){const batch=await Promise.all(parts.slice(start,start+2).map(async part=>{if(!/^\.\/data\/volumes\/[A-Za-z0-9_.-]+\.json$/.test(part.path))throw new Error('Invalid index path.');const r=await fetch(part.path,{signal:AbortSignal.timeout(45000)});if(!r.ok)throw new Error(`Could not load ${volume.year} index (${r.status}).`);return validPart(await r.json(),volume.id);}));pages.push(...batch.flat());$('#result-note').textContent=`Loading ${volume.city}, ${volume.year}: ${pages.length.toLocaleString()} of ${volume.page_count.toLocaleString()} indexed pages…`;}if(pages.length!==volume.page_count)throw new Error('An edition is missing pages. Please reload after publication completes.');worker.postMessage({type:'volume',volume:{...volume,pages}});state.loaded.add(volume.id);}
$('#search-form').onsubmit=async event=>{event.preventDefault();if(state.busy||!state.catalogue||!worker)return;const query=$('#query').value.trim();if(query.length<2)return;const city=$('#city').value,edition=$('#edition').value,volumes=state.catalogue.volumes.filter(v=>(city==='all'||v.city===city)&&(edition==='all'||v.id===edition)).sort((a,b)=>a.year-b.year);setBusy(true);$('#result-note').textContent='Loading only the selected editions, then searching on this device…';try{for(const volume of volumes)await loadVolume(volume);state.request++;worker.postMessage({type:'search',request:state.request,ids:volumes.map(v=>v.id),query,options:{mode:$('#mode').value,limit:200,includeSurrounding:$('#surrounding').checked}});}catch(error){setBusy(false);$('#result-note').textContent=error.message+' Your previous results have been retained.';}};
$('#city').onchange=updateEditions;$('#more').onclick=()=>{state.shown+=20;render();};$('#show-saved').onclick=()=>{showSaved();$('#results-title').focus();};$('#clear-saved').onclick=()=>{state.saved=[];persist();if(state.savedView)render();};$('#export').onclick=()=>{const rows=activeRows(),url=URL.createObjectURL(new Blob([exportCSV(rows)],{type:'text/csv;charset=utf-8'})),a=el('a');a.href=url;a.download='addresschronicle-evidence.csv';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);};
try{const r=await fetch('./data/catalogue.json');if(!r.ok)throw new Error('The published collection catalogue is unavailable.');const data=await r.json();if(data.schema_version!==1||!Array.isArray(data.volumes)||!data.volumes.length)throw new Error('Invalid collection catalogue.');state.catalogue=data;$('#city').replaceChildren(...[...new Set(data.volumes.map(v=>v.city))].sort().map(c=>option(c,c)),option('all','All collections'));$('#city').value='Vancouver';updateEditions();$('#status').textContent=`${data.volumes.length} directory editions · ${data.total_pages.toLocaleString()} searchable pages · sources checked ${new Date(data.retrieved_at).toLocaleDateString('en-CA',{day:'numeric',month:'short',year:'numeric',timeZone:'UTC'})}`;$('#examples').append(el('span','Try a search'));for(const example of data.examples){const b=el('button',example.label);b.type='button';b.onclick=()=>{if(state.busy)return;$('#city').value=example.city;updateEditions();$('#query').value=example.query;$('#search-form').requestSubmit();};$('#examples').append(b);}for(const volume of data.volumes){const box=el('article',undefined,'volume');box.append(el('p',String(volume.year),'edition'),el('h3',volume.title),el('p',`${volume.city} collection · ${volume.page_count.toLocaleString()} indexed pages`),el('p',volume.scope),el('p',`Contributor: ${Array.isArray(volume.contributor)?volume.contributor.join('; '):volume.contributor||'See source item'}`),link('Browse this source',volume.item_url));const choose=el('button','Use this edition','secondary use-volume');
    choose.onclick=()=>{
      if(state.busy)return;
      $('#city').value=volume.city;
      updateEditions();
      $('#edition').value=volume.id;
      editSearch();
    };
    box.append(choose);
    $('#volumes').append(box);}}catch(error){$('#status').textContent=error.message;$('#search-button').disabled=true;}savedCount();
