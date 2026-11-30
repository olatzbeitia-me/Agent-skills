// node extract.js <L> : write <L>/beats.json from <L>/spec.js (say fields + SAY registry), and <L>/chapters.json (scene -> chapter title)
const fs=require('fs');const L=process.argv[2];const rows=[];const SAY={};const CH={};
global.say=o=>Object.assign(SAY,o);
global.intro=(id,h,t)=>{CH[id]='Introduction';rows.push([id,h,SAY[h]],[id,t,SAY[t]])};
global.recap=(id,r,o)=>{CH[id]='Recap';rows.push([id,r,SAY[r]],[id,o,SAY[o]])};
// Chapter title = the section title shown on screen (its framework layer, or e.g. 'Quick check').
global.section=(id,l,c,specs,title)=>{CH[id]=title??(l==null?undefined:LAYERS[l])??id.replace(/^S\d+_/,'').replace(/_/g,' ');specs.forEach(s=>rows.push([id,s.b,s.say]))};
eval(fs.readFileSync(`${L}/spec.js`,'utf8').replace(/^const (LECT|LAYERS) =/gm,'global.$1 =').replace(/^say\(/m,'global.say('));
const bad=rows.filter(r=>!r[2]);if(bad.length)throw 'missing say: '+bad.map(r=>r[1]);
const ids=rows.map(r=>r[1]);if(new Set(ids).size!==ids.length)throw 'dup beat ids';
fs.writeFileSync(`${L}/beats.json`,JSON.stringify(rows,null,0));fs.writeFileSync(`${L}/chapters.json`,JSON.stringify(CH));
const w=rows.reduce((a,r)=>a+r[2].split(/\s+/).length,0),est=w/2.65/60;console.log(L,rows.length,'beats',w,'words ≈',est.toFixed(1),'min');
// Length guide: viewers' median watch time tops out near 6 min (see references/learning-design.md). Warn before paying for TTS.
const MAX=parseFloat(process.env.LECTURE_MAX_MIN||'6');
if(est>MAX)console.log(`LONG ${L}: ≈${est.toFixed(1)} min of speech, over the ${MAX} min guide. Split into 2 lectures at a section boundary, or set LECTURE_MAX_MIN to override.`);
