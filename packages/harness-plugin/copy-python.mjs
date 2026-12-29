import { cp } from 'node:fs/promises'
await cp('../../python/src/repropilot', 'python/repropilot', {recursive:true, filter: p => !p.includes('__pycache__')})
