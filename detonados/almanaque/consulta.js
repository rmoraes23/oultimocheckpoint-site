;(()=>{
const id=key+'-colecao-v1',boxes=all('.pick input')
let chosen=[],stage='',missing=false
try{chosen=JSON.parse(localStorage.getItem(id))||[]}catch{}
function filter(box){
 const q=norm(box.value.trim()),parent=box.closest('article')
 let n=0
 parent.querySelectorAll('.record').forEach(row=>{
  row.hidden=!norm(row.textContent).includes(q)||(parent.id==='coleta'&&((stage!==''&&stage!==row.dataset.n)||(missing&&row.querySelector('input').checked)))
  if(!row.hidden)n++
 })
 box.nextElementSibling.textContent=(parent.id==='coleta'&&stage?'Etapa '+stage+' • ':'')+n+' registros visíveis'
}
function render(){
 const active=boxes.filter(x=>x.checked),sum=active.reduce((n,x)=>n+Number(x.dataset.units),0),cap=$('#meter').max
 $('#score').textContent=sum+' de '+cap+(cap===24?' • '+Math.floor(sum/4)+' de 6 corações completos':' • faltam '+(cap-sum))
 $('#meter').value=sum
 $('#faltam').setAttribute('aria-pressed',missing)
 filter($('#coleta .lookup'))
 try{localStorage.setItem(id,JSON.stringify(active.map(x=>x.value)))}catch{}
}
boxes.forEach(t=>{t.checked=chosen.includes(t.value);t.onchange=render})
all('.lookup').forEach(box=>{box.oninput=()=>filter(box);filter(box)})
$('#faltam').onclick=()=>{missing=!missing;render()}
function collect(n){stage=n;missing=false;$('#coleta .lookup').value='';render()}
$('#todos').onclick=()=>collect('')
all('a[href="#coleta"]').forEach(a=>a.addEventListener('click',()=>collect(a.dataset.ch||'')))
links.forEach(a=>a.addEventListener('click',()=>{
 const box=$(a.hash).querySelector('.lookup')
 if(box){box.value=search.value;filter(box)}
}))
function locate(){
 if(!/^#rota\d+$/.test(location.hash))return
 const d=$(location.hash)
 if(!d)return
 if(d.closest('.guard'))d.closest('.guard').open=true
 d.open=true;requestAnimationFrame(()=>d.scrollIntoView())
}
if($('#sword'))$('#sword').onchange=()=>{
 let k=Number($('#sword').value)
 all('#feras tr').forEach(tr=>{for(let j=3;j<=6;j++)tr.children[j-1].hidden=!!k&&j!==k})
}
render();locate();window.addEventListener('hashchange',locate)
})()
