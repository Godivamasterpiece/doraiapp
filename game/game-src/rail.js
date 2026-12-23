const track=$('track')
track.value=progress.track||''
const inTrack=p=>!track.value||p.track===track.value
function move(delta){
 let i=pos
 do{i=(i+delta+puzzles.length)%puzzles.length}while(!inTrack(puzzles[i]))
 go(i)
}
track.onchange=()=>{
 progress.track=track.value
 go(inTrack(puzzles[pos])?pos:puzzles.findIndex(inTrack))
 locate()
}
const topics=[...new Set(puzzles.map(p=>p.topic))]
const manual=progress.manual??={}
const checked=i=>manual[key(mode,i)]??!!progress.won[key(mode,i)]
const folded=new Set()
let previous=null
function drawList(follow=false){
 const current=puzzles[pos], q=$('search').value.toLowerCase().trim(), filter=$('filter').value, difficulty=$('difficulty').value
 const active=puzzles.filter(inTrack),total=active.filter(p=>checked(p.number-1)).length
 $('total').textContent=total+' / '+active.length
 $('fill').style.width=(100*total/active.length)+'%'
 if(previous!==key()){folded.delete(current.topic);previous=key()}
 const groups=new Map(topics.map(t=>[t,[]]))
 for(const p of active){
  const i=p.number-1,k=key(mode,i),done=checked(i)
  if(q&&!(p.number+' '+p.title+' '+p.topic).toLowerCase().includes(q))continue
  if(difficulty&&difficulty!==p.difficulty)continue
  if(filter==='done'&&!done||filter==='todo'&&done||filter==='started'&&(done||!progress.started[k]))continue
  const elapsed=states[k]?.elapsed??progress.times[k]
  groups.get(p.topic).push('<div class="task '+(i===pos?'current':'')+'" id="item-'+i+'">'+
    '<input type="checkbox" aria-label="Mark '+esc(p.title)+' complete" data-toggle="'+i+'" '+(done?'checked':'')+'>'+
    '<button data-go="'+i+'" '+(pos===i?'aria-current="true"':'')+'><span><b>'+String(p.number).padStart(3,'0')+'</b>'+esc(p.title)+'</span>'+
    (elapsed?'<small>'+time(elapsed)+'</small>':'')+'<i class="'+p.difficulty+'" title="'+p.difficulty+'">'+p.difficulty[0]+'</i></button></div>')
 }
 let html=''
 for(const [topic,rows] of groups){
  if(!rows.length)continue
  const members=puzzles.filter(p=>p.topic===topic)
  const open=!folded.has(topic)||q
  html+='<button class="group" data-topic="'+topics.indexOf(topic)+'" aria-expanded="'+!!open+'"><span>'+esc(topic)+'</span><small>'+members.filter(p=>checked(p.number-1)).length+'/'+members.length+'</small>'+icon(open?'left':'right')+'</button>'
  if(open)html+=rows.join('')
 }
 const list=$('list')
 list.innerHTML=html||'<p class="center dim">No matching problems.<br><button onclick="locate()">Clear filters</button></p>'
 const row=$('item-'+pos)
 if(follow&&row){
  const a=row.getBoundingClientRect(),b=list.getBoundingClientRect()
  if(a.top<b.top+42||a.bottom>b.bottom)list.scrollTop+=a.top-b.top-b.height/3
 }
}
function locate(){
 for(const name of ['search','filter','difficulty'])$(name).value=''
 folded.delete(puzzles[pos].topic)
 drawList(true)
}
function openRail(){
 document.body.classList.add('listing')
 drawList(true)
 $('closeList').focus()
}
function closeRail(){document.body.classList.remove('listing')}
$('list').addEventListener('click',e=>{
 const btn=e.target.closest('button')
 if(!btn)return
 if(btn.dataset.go!=null)go(+btn.dataset.go)
 if(btn.dataset.topic!=null){
  const topic=topics[btn.dataset.topic]
  if(folded.has(topic))folded.delete(topic)
  else folded.add(topic)
  drawList()
 }
})
$('list').addEventListener('change',e=>{
 const i=+e.target.dataset.toggle
 manual[key(mode,i)]=e.target.checked
 save();drawList()
})
for(const name of ['search','filter','difficulty'])$(name).oninput=()=>{drawList();$('list').scrollTop=0}
function shuffleDeck(){
 const options=puzzles.filter(p=>inTrack(p)&&p.number!==pos+1&&!checked(p.number-1))
 go(mix(options.length?options:puzzles.filter(inTrack))[0].number-1)
}
