import assert from 'node:assert/strict'
import { apply, inject } from './dist/index.js'
let tool
apply({ tools: { register(value) { tool = value } } })
assert.deepEqual(inject, ['tools'])
assert.equal(tool.name, 'repropilot')
const response = JSON.parse(await tool.execute({operation:'healthcheck',input:'{}'}))
assert.equal(response.status, 'ok')
assert.equal(response.data.protocol, '1')
const error = JSON.parse(await tool.execute({operation:'inspect_repo',input:'{"path":"/"}'}))
assert.equal(error.status, 'error')
console.log('Plugin registration and Python bridge smoke test passed')
