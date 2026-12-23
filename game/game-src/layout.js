function description(p){
 function example([args,out]){
  return '<div class="example"><div><span class="dim">Input &nbsp;</span>'+esc(args.map(fmt).join(', '))+'</div><div><span class="dim">Output </span><span class="mint">'+esc(fmt(out))+'</span></div></div>'
 }
 return '<div class="problem"><h3>'+icon("book")+' Problem</h3><p>'+esc(p.prompt)+'</p>'+example(p.tests[0])+'<details><summary>More examples</summary>'+p.tests.slice(1,3).map(example).join("")+'</details></div>'
}
function layout(){
 const p=puzzles[pos],count=s.gaps.length
 const label=mode===0?'Restore '+count+' missing line'+(count>1?'s':''):'Select the faulty line'
 const refresh=mode===0?'New blanks':'New bug'
 const hints=s.hint?'<div class="tip">'+esc(p.hint)+(s.hint===2?'\n\n'+esc(s.gaps.map(x=>'Line '+x[0]+' → '+x[1]).join('\n')):'')+'</div>':''
 const foot='<div class="foot"><div class="row"><button class="secondary" onclick="hint()" '+(s.done||s.hint===2?'disabled':'')+'>'+icon('hint')+(s.hint?'Reveal':'Hint')+'</button><button class="icon" title="'+refresh+'" aria-label="'+refresh+'" onclick="fresh()">'+icon('reset')+'</button><small class="hide">'+p.tests.length+' cases</small></div><button class="primary" id="submit" onclick="submitCode()">'+(s.done?'Next card '+icon('right'):icon('play')+' Run tests <small class="hide" style="color:#194d42">Ctrl ↵</small>')+'</button></div>'
 return description(p)+'<section class="editor"><div class="tools"><div class="row">'+icon('code')+'<strong>Python</strong><span class="dim"> / '+label+'</span></div><div class="row time">'+icon('clock')+'<span id="clock">'+clock()+'</span></div></div><div class="code">'+code()+'</div>'+hints+'<div id="result" aria-live="polite">'+s.msg+'</div>'+foot+'</section>'
}
