import {predict} from './site/model.js'
import fs from 'node:fs'
import assert from 'node:assert/strict'
const m=JSON.parse(fs.readFileSync('site/model.json'))
const g=JSON.parse(fs.readFileSync('site/map.json'))
assert.equal(m.names.length,27)
assert.equal(m.train+m.test,7995)
assert.equal(m.listings.length,m.test)
assert.equal(g.features.reduce((a,b)=>a+b.properties.n,0),7995)
assert.equal(g.features.length,31)
assert.equal(new Set(g.features.map(f=>f.properties.cluster).filter(Boolean)).size,5)
assert(Math.abs(predict(m,m.check[0]).price-m.check[1])<.001)
for(let i=0;i<m.names.length;i++){
 const x=[120,100,3,2,2,2200,1,0,1,0,0,0,...m.names.map((_,j)=>+(i===j))]
 const p=predict(m,x,true)
 assert(Math.abs(p.base+p.values.reduce((a,b)=>a+b)-p.score)<1e-8)
 assert(p.price>0)
}
console.log('OK: 27 districts, 31 areas, 5 clusters, prediction parity and SHAP additivity')
