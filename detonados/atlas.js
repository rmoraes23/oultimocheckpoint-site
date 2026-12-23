const tasks=all('.task')
let pending=false
function memory(k){
 try{const v=JSON.parse(localStorage.getItem(k));return Array.isArray(v)?v:[]}catch{return []}
}
function filter(box){
 const q=norm(box.value.trim()),root=box.closest('article')
 let total=0
 root.querySelectorAll('.filtergroup').forEach(d=>{
  let hits=0
  for(const row of d.querySelectorAll('tr:has(td),details.filtergroup > label')){
   row.hidden=(pending&&!!row.querySelector(':checked'))||(!norm(row.textContent+' '+d.firstElementChild.textContent).includes(q))
   if(!row.hidden)hits++
  }
  d.hidden=!hits
  if(q)d.open=!!hits
  total+=hits
 })
 box.nextElementSibling.textContent=total+' registros'+(pending&&root.id!=='bestiario'?' • somente pendências':'')
}
function tally(){
 const groups=[['#c1','Rota',checks],['#arsenal','Equipamentos',tasks.filter(x=>x.value.startsWith('eq'))],['#segredos','Segredos',tasks.filter(x=>x.value.startsWith('sec'))],['#finais','Finais',tasks.filter(x=>x.value.startsWith('end'))]]
 const n=xs=>xs.filter(x=>x.checked).length
 let total=[...checks,...tasks]
 const pct=(100*n(total)/total.length).toLocaleString('pt-BR',{maximumFractionDigits:1})
 $('#total').innerHTML='<strong>'+pct+'% • '+n(total)+' de '+total.length+' metas</strong>'+groups.map(([link,label,xs])=>'<a href="#'+link.slice(1)+'">'+label+' · '+n(xs)+' / '+xs.length+'</a><progress value="'+n(xs)+'" max="'+xs.length+'"></progress>').join('')
 const remaining=checks.filter(c=>!c.checked)
 $('#remaining').hidden=!pending
 $('#remaining').innerHTML=remaining.length?remaining.map(c=>'<a href="#'+c.value+'">'+c.value.slice(1)+' · '+c.closest('article').querySelector('h2').textContent+'</a>').join(''):'Rota concluída.'
 tasks.filter(t=>t.value.startsWith('end')).forEach(t=>t.closest('label').hidden=pending&&t.checked)
 try{localStorage.setItem(key+'-extra',JSON.stringify(tasks.filter(x=>x.checked).map(x=>x.value)))}catch{}
 all('input.local').forEach(filter)
}
const past=memory(key+'-extra')
$('#pending').insertAdjacentHTML('afterend','<div hidden class="quick" id="remaining"></div>')
tasks.forEach(t=>{t.checked=past.includes(t.value);t.onchange=tally})
checks.forEach(c=>c.addEventListener('change',tally))
all('input.local').forEach(s=>s.oninput=()=>filter(s))
$('#pending').onclick=()=>{pending=!pending;$('#pending').textContent=pending?'Exibir todas as metas':'Mostrar somente pendências';tally()}
tally()
links.forEach(a=>a.addEventListener('click',()=>{
 const box=$(a.hash).querySelector('.local')
 if(box){box.value=search.value;filter(box)}
}))
function route(){
 const hub=location.hash==='#central'
 $('#hub').hidden=!hub
 $('.wrap').hidden=$('.cover').hidden=$('#up').hidden=hub
 $('#centralLink').href=hub?'#topo':$('#centralLink').dataset.target
 $('#centralLink').textContent=hub?'Voltar ao guia':'Detonados'
 if(hub){showLibrary();window.scrollTo(0,0)}
 const dest=document.getElementById(location.hash.slice(1))
 if(!hub&&dest){
  if(dest.matches('details'))dest.open=true
  if(dest.closest('.guard'))dest.closest('.guard').open=true
  requestAnimationFrame(()=>dest.scrollIntoView())
 }
}
window.addEventListener('hashchange',route)
window.addEventListener('pageshow',()=>{if(!$('#hub').hidden)showLibrary()})
route()
