import assert from "node:assert/strict"
import {session,capabilities} from "../adapters/sdk.mjs"
let last
for(const host of ["netflix","primevideo","jiohotstar","youtube","unknown"]){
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
