const get=id=>document.getElementById(id)
const slider=get('year'), last=new Date().getFullYear()
slider.max=last
get('end').textContent=last
for(let i=0;i<=5;i++)get('ticks').append(Object.assign(document.createElement('span'),{textContent:Math.round(1996+i*(last-1996)/5)}))
let revision=0,timer,slowReplay
function resetReplay(){
 clearTimeout(slowReplay)
 get('openLink').textContent='Open snapshot ↗'
 get('progress').textContent=''
}
function search(delay=0){
 const id=++revision, year=+slider.value, site=get('site').value.trim()
 history.replaceState({site,year}, "")
 resetReplay()
 clearTimeout(timer)
 get('num').textContent=year
 get('prev').disabled=year===1996
 get('next').disabled=year===last
 const status=get('status'),detail=get('detail'),link=get('openLink'),calendar=get('calendar')
 link.hidden=calendar.hidden=true
 status.textContent='Searching the Wayback index…'
 detail.textContent=site+' · '+year
 timer=setTimeout(async()=>{
 try{
 const key='archive:'+new URLSearchParams({site,year})
 let data
 try{
  const cached=JSON.parse(sessionStorage.getItem(key))
  if(cached && Date.now()-cached.time<300000 && cached.data.link.startsWith('https://web.archive.org/web/'))data=cached.data
 }catch{}
 if(!data){
 const res=await fetch('/api?'+key.slice(8),{signal:AbortSignal.timeout(12000)})
 if(id!==revision)return
 if(res.status===400){status.textContent='Enter a domain such as example.com';return}
 if(!res.ok)throw Error()
 data=await res.json()
 if(data.state==='found'){
  try{sessionStorage.setItem(key,JSON.stringify({data,time:Date.now()}))}catch{}
 }
 }
 if(id!==revision)return
 calendar.href=data.calendar
 calendar.hidden=false
 if(data.state==='found'){
 status.textContent='Captured '+data.date
 link.href=data.link
 link.hidden=false
 }else status.textContent=data.state==='missing'?'No nearby snapshot found':'Wayback unavailable. Try the calendar.'
 }catch{if(id===revision)status.textContent='Lookup failed. Press Explore to retry.'}
 },delay)
}
document.querySelector('form').onsubmit=e=>{e.preventDefault();search()}
document.querySelectorAll('nav button').forEach(b=>b.onclick=()=>{get('site').value=b.textContent;search()})
slider.oninput=()=>search(350)
get('prev').onclick=()=>{slider.stepDown();search(250)}
get('next').onclick=()=>{slider.stepUp();search(250)}

if(history.state?.site){
 get('site').value=history.state.site
 slider.value=history.state.year
}
const replay=get('openLink')
replay.onclick=e=>{
 if(e.ctrlKey || e.metaKey || e.shiftKey || e.altKey)return
 replay.textContent='Opening Wayback…'
 get('progress').textContent='Waiting for Internet Archive to send the page…'
 clearTimeout(slowReplay)
 slowReplay=setTimeout(()=>{
  get('progress').textContent='Wayback is slow to respond. You can wait or try another capture in Browse calendar.'
  replay.textContent='Retry snapshot ↗'
 },6000)
}
window.addEventListener('pageshow',resetReplay)
search()
