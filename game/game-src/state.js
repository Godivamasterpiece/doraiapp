const storeName='dorai.infrarush.v1'
function read(name){
 try{return JSON.parse(localStorage.getItem(name))}catch{return null}
}
function write(name,value){
 try{localStorage.setItem(name,JSON.stringify(value))}
 catch{$('storage').textContent='Browser storage unavailable. Progress is temporary.'}
}
const progress=read(storeName)||{xp:0,streak:0,won:{},times:{},started:{}}
let mode=progress.mode??0,pos=progress.pos??0,states={},s,busy=false,runner=null,limit,ready=false
function key(m=mode,i=pos){return m+':'+puzzles[i].id}
function save(){write(storeName,progress)}
function saveDraft(){
 if(!s)return
 progress.mode=mode;progress.pos=pos
 if(s.elapsed||s.values.length)progress.started[key()]=true
 if(s.done)progress.times[key()]=s.elapsed
 write(storeName+':'+key(),{...s,msg:''})
 save()
}
function loadDraft(){
 const d=read(storeName+':'+key())
 if(!d?.lines||!d.gaps?.length)return make()
 if(d.done)d.msg=progress.won[key()]?'<span class="pass">Completed · '+time(d.elapsed)+'</span>':'Reference match · No Python tests run.'
 return d
}
function make(){
 const p=puzzles[pos],lines=p.code.split('\n')
 let gaps
 if(mode===0){
  const count=Math.min(p.lines.length,Math.max(1,Math.ceil(p.lines.length/3)))
  const selected=mix(p.lines).slice(0,count)
  gaps=selected.sort((a,b)=>a-b).map(l=>[l,lines[l-1].trim()])
 }else{
  const [l,bug]=mix(p.bugs)[0]
  gaps=[[l,lines[l-1].trim(),bug]]
  lines[l-1]=bug
 }
 return {lines,gaps,values:[],elapsed:0,msg:'',hint:0}
}
window.addEventListener('pagehide',saveDraft)

