const fs=require('fs'),assert=require('node:assert/strict')
const raw=fs.readFileSync(require('node:path').join(__dirname,'../docs/CMTS-Layouts.html'),'utf8').split('<script>')[1]
const engine=raw.split('const $=')[0]+raw.slice(raw.indexOf('function planRoom'),raw.indexOf('function svg('))
const code=raw.slice(raw.indexOf('function encodePlan('),raw.indexOf('async function copyPlan'))
const {plots,solve,planRoom,planLayout,encode}=Function(engine+';let views=[],choices=[],mode=[0],selection=[],placement=[];'+code+';return {plots,solve,planRoom,planLayout,encode(v,a,i,j){views=[v];choices=[[a]];selection=[i];placement=[j];return encodePlan(0,i>=0)}}')()
let total=0,blocks=0
function decoded(text){
 let [prefix,dims,cells,sum]=text.split(':')
 assert.equal(prefix,'CMTS-PLAN/1')
 let check=2166136261
 for (let c of Buffer.from(text.slice(0,-9)))check=Math.imul(check^c,16777619)
 assert.equal((check>>>0).toString(16).padStart(8,'0'),sum)
 let W=+dims.slice(0,3),H=+dims.slice(3)
 assert.equal(W*H,cells.length)
 let result=[]
 for(let i=0;i<cells.length;i++)if(/\d/.test(cells[i])){
  const d=+cells[i]
  if(d!==4)assert.equal(cells[i+(d%2?W:1)],'-')
  result.push([i%W,Math.floor(i/W),d])
 }
 return result
}
function verify(v,q){
 const a=planLayout(v,q),s=encode(v,a,-1,-1)
 assert.deepEqual(decoded(s),q.data.slice().sort(([x,y],[u,t])=>y-t||x-u))
 for(let [i,b]of a.sets.entries()){
  let first=encode(v,a,i,-1)
  const items=decoded(first)
  assert.equal(items.length,b.code.replaceAll('|','').length)
  for(let j=0;j<b.places.length;j++){
   assert.equal(encode(v,a,i,j),first);blocks++
  }
 }
 total++
}
for(let p of plots)for(let k of [0,1]){
 let v=planRoom(p,k)
 for(const q of solve(p,k))verify(v,q)
}
console.log({total,blocks})
