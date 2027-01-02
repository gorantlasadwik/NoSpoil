import assert from "node:assert/strict"
import {session,capabilities} from "../adapters/sdk.mjs"
let last
for(const host of ["netflix","primevideo","jiohotstar","youtube","aha","zee5","jiocinema","sonyliv","airtelxstream","xstreamplay","hoichoi","sunnxt","mxplayer","unknown"]){
 const c=session(host,()=>assert.fail("unauthorised display"))
 assert.equal(c.caps.network,false)
 assert.throws(()=>c.attach("title",[]),/permission_denied/)
}
const c=session("owned-html",text=>{last=text})
const spans=[{start:0,end:100,text:"first"},{start:100,end:200,text:"second"}]
const g=c.attach("a",spans)
assert.equal(c.attach("a",spans),g)
assert.ok(c.observe(g,100));assert.deepEqual(last,["second"])
const g2=c.seek();assert.equal(c.observe(g,140),false)
c.observe(g2,20);assert.deepEqual(last,["first"])
c.observe(g2,24,250001);assert.equal(c.observe(g2,25,250001),false)
assert.deepEqual(last,[])
const g3=c.attach("b",spans)
assert.equal(c.observe(g2,45),false)
c.detach();c.detach();assert.equal(c.observe(g3,123),false)
assert.throws(()=>c.attach("bad",[{start:1,end:0,text:"x"}]),/bad_input/)
console.log("PASS simulated permission, generation, duplicate attach, discontinuity, double detach and ordering")

const {lookAhead}=await import("../adapters/sdk.mjs")
assert.throws(()=>lookAhead("youtube"),/permission_denied/)
const q=lookAhead("owned-html"),one=q.reset(0)
const f=(start,end=start+300)=>({start,end,text:"ready"})
assert.equal(q.offer(one,f(249999)),"keep_original")
assert.equal(q.offer(one,f(2000001)),"later")
const input=f(250000)
assert.equal(q.offer(one,input),"queued");input.text="mutated"
assert.equal(q.offer(one,input),"overlap")
assert.equal(q.active(one),null)
assert.ok(q.observe(one,250000));assert.equal(q.active(one).text,"ready")
assert.ok(q.observe(one,250300));assert.equal(q.active(one),null)
for(let i=0;i<128;i++)assert.equal(q.offer(one,f(1000000+i*500)),"queued")
assert.equal(q.offer(one,f(1500000)),"full")
assert.ok(q.observe(one,250301,250001))
assert.equal(q.observe(one,250302,-250001),false)
const two=q.reset(30000)
assert.equal(q.offer(one,input),"stale")
assert.equal(q.observe(two,29999),false)
assert.equal(q.active(two),null)
console.log("PASS owned stream horizon, margin, bounds, overlaps, suspension, stale epochs and seek")
