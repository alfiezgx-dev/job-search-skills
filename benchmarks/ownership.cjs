'use strict'
// Report both misses and excess suggestions. Never execute a fetched baseline.
const api = require('../docs/explore-engine.js')
const rows = require('./ownership.json')
const assert = require('node:assert/strict')
let exact=0, extra=0, missing=0
for (const [phrase,...wanted] of rows) {
  const result=api.suggest(phrase,'en')
  assert.deepEqual(result,api.suggest(phrase,'zh'))
  if (JSON.stringify(result)===JSON.stringify(wanted)) exact++
  else console.log(JSON.stringify({phrase,wanted,result}))
  extra+=Number(result.some(id=>!wanted.includes(id)))
  missing+=Number(wanted.some(id=>!result.includes(id)))
}
console.log({examples:rows.length,exact,extra,missing})
assert.equal(rows.length,16)
assert.ok(exact>=14 && extra<=2 && missing===0)
