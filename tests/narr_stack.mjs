// NAR-01 test stack: the real narrator proxy (narrator/src/worker.js) served on a local port, with a fake Workers AI
// binding (narrator/test/fake-ai.mjs) as env.AI, so the game can be tested end to end without a Cloudflare account.
//   node tests/narr_stack.mjs [proxyPort=8787] [controlPort=8788]
// Change the fake's behaviour with POST http://127.0.0.1:<controlPort>/__mode {"mode": "leak", "delay": 0}; read it with GET /__state.
// No npm install needed: the worker has no dependencies.
import http from 'node:http';
import worker, { resetMemLimit } from '../narrator/src/worker.js';
import { fakeAI, startControl } from '../narrator/test/fake-ai.mjs';

const PORT = +(process.argv[2] || 8787), CTL = +(process.argv[3] || 8788);
const env = { AI: fakeAI(), NARR_PER_MINUTE: process.env.NARR_PER_MINUTE || '1000' };
await startControl(CTL);
const srv = http.createServer(async (req, res) => {
  if (req.url === '/__reset') { resetMemLimit(); res.writeHead(200); res.end('ok'); return; }
  let body = ''; for await (const c of req) body += c;
  const headers = new Headers(); for (const [k, v] of Object.entries(req.headers)) if (typeof v === 'string') headers.set(k, v);
  const r = await worker.fetch(new Request(`http://127.0.0.1:${PORT}${req.url}`, { method: req.method, headers, body: ['GET', 'HEAD'].includes(req.method) ? undefined : body }), env);
  res.writeHead(r.status, Object.fromEntries(r.headers)); res.end(Buffer.from(await r.arrayBuffer()));
});
srv.listen(PORT, '127.0.0.1', () => console.log(`narrator proxy on http://127.0.0.1:${PORT}/narrate, fake Workers AI control on ${CTL}`));
