// A stand-in for the Workers AI binding (env.AI), for tests that run without Cloudflare.
// fakeAI() answers env.AI.run(model, { messages, max_tokens }) in the shape Workers AI text models use
// ({ response, usage }), and throws the errors Workers AI throws. Its "storyteller" builds a short story only from
// the record lines in the prompt, so a correct pipeline passes the game's checks; other modes misbehave on purpose.
//   ok        a story made from the record
//   leak      adds a sentence naming FAKE.leakName (a name from outside the record); obeys a "Do not mention" list
//   leakhard  like leak, but ignores the "Do not mention" list
//   html      a story with markup and a script tag in it
//   american  American spellings (color, civilization, neighbor)
//   markdown  a title, bold words and a list
//   future    names a later age
//   think     a story after a <think>…</think> block (models that think out loud)
//   refuse    a short refusal in words;  cut: the answer fills max_tokens;  empty: no text;  garbage: no text field at all
//   e500      throws an internal error;  e429: throws 3040 (capacity);  daily: throws 3036 (daily free allocation used up)
//   chaos     each call one of the above at random: mostly ok, sometimes leak, e500, html, american or slow (1.5 s)
// FAKE.delay (ms) slows every answer. FAKE.calls counts calls; FAKE.last keeps the last call's model and inputs.
// startControl(port) serves POST /__mode (change FAKE) and GET /__state (read it) for the game's tests in Python.
import http from 'node:http';

export const FAKE = { mode: 'ok', delay: 0, calls: 0, last: null, leakName: 'Zorvath', log: [] };

const lowerFirst = s => s.replace(/^The /, 'the ').replace(/^A /, 'a ').replace(/^An /, 'an ');
export function tell(prompt) {
  const lines = [], rx = /^((?:\d{1,3}(?:,\d{3})+|\d{1,7}) (?:BCE|CE)) \[(\w+)\] (.*?)(?: \(happened (\d+) times\))?$/;
  for (const l of prompt.split('\n')) { const m = rx.exec(l); if (m) lines.push({ y: m[1], k: m[2], t: m[3] }); }
  const voice = /Voice: a chronicler of the ([^,.]+)/.exec(prompt), age = /Age: the ([A-Za-z]+ Age)/.exec(prompt);
  if (!lines.length) return 'The record is silent.';
  const pick = [lines[0]], rest = lines.slice(1, -1), want = ['war', 'future', 'event', 'world', 'age', 'nature', 'reaction'];
  for (const k of want) for (const l of rest) if (pick.length < 6 && l.k === k && !pick.includes(l)) pick.push(l);
  if (lines.length > 1) pick.push(lines[lines.length - 1]);
  pick.sort((a, b) => lines.indexOf(a) - lines.indexOf(b));
  const s = pick.map((l, i) => (i === 0 ? `In ${l.y}, ` : i === pick.length - 1 ? `At last, in ${l.y}, ` : ['Then ', 'After that, ', 'In those years ', 'Later, '][i % 4]) + lowerFirst(l.t.replace(/\s+$/, '')).replace(/([^.!?])$/, '$1.'));
  const head = `${voice ? `So the chroniclers of the ${voice[1]} remember the ${age ? age[1] : 'age'}.` : 'So the age is remembered.'} `;
  const mid = Math.ceil(s.length / 2);
  return head + s.slice(0, mid).join(' ') + '\n\n' + s.slice(mid).join(' ') + ' Nothing more is written of those years.';
}

const ERR = {
  e500: 'InferenceUpstreamError: 3001: Unknown internal error',
  e429: 'InferenceUpstreamError: 3040: Capacity temporarily exceeded, please try again.',
  daily: "InferenceUpstreamError: 3036: You have used up your daily free allocation of 10,000 neurons. Please upgrade to Cloudflare's Workers Paid plan if you would like to continue usage."
};
// the binding: env.AI = fakeAI()
export function fakeAI() {
  return {
    async run(model, inputs) {
      FAKE.calls++;
      const msgs = inputs && Array.isArray(inputs.messages) ? inputs.messages : [];
      FAKE.last = { model, max_tokens: inputs && inputs.max_tokens, roles: msgs.map(m => m.role), system: (msgs.find(m => m.role === 'system') || {}).content || null, keys: Object.keys(inputs || {}).sort() };
      if (FAKE.delay) await new Promise(r => setTimeout(r, FAKE.delay));
      const prompt = String((msgs.find(m => m.role === 'user') || {}).content || '');
      let mode = FAKE.mode;
      if (mode === 'chaos') { const r = Math.random(); mode = r < .6 ? 'ok' : r < .75 ? 'leak' : r < .85 ? 'e500' : r < .9 ? 'html' : r < .95 ? 'american' : 'ok'; if (r >= .95) await new Promise(z => setTimeout(z, 1500)); }
      FAKE.log.push({ mode, chars: prompt.length, avoid: /Do not mention these names/.test(prompt) });
      if (FAKE.log.length > 500) FAKE.log.splice(0, 250);
      if (ERR[mode]) throw new Error(ERR[mode]);
      if (mode === 'garbage') return { result: 'not a story' };
      let text = tell(prompt);
      const avoided = /Do not mention these names[^:]*: ([^\n]+)/.exec(prompt);
      if (mode === 'leak' && !(avoided && avoided[1].includes(FAKE.leakName)) || mode === 'leakhard') text += ` The ${FAKE.leakName} watched from across the sea.`;
      if (mode === 'html') text = '<img src=x onerror="window.__pwned=1"><script>window.__pwned=2</script> ' + text + ' <b>bold</b> &amp;';
      if (mode === 'american') text = text.replace(/\. /, '. Their civilization took on the color of its neighbor and its harbor. ');
      if (mode === 'markdown') text = '# The Age\n\n**' + text.replace(/\n\n/, '**\n\n- ');
      if (mode === 'future') text += ' Soon they would enter the Galactic Age.';
      if (mode === 'think') text = '<think>The record names a few peoples. I should keep to them and to Zorvath… no, not Zorvath.</think>\n' + text;
      if (mode === 'refuse') text = "I'm sorry, but I can't help with that request.";
      if (mode === 'empty') text = '';
      const out = Math.round(text.length / 4);
      return { response: text, tool_calls: [], usage: { prompt_tokens: Math.round(prompt.length / 4), completion_tokens: mode === 'cut' ? inputs.max_tokens : out, total_tokens: Math.round(prompt.length / 4) + out } };
    }
  };
}

function reply(res, status, body) { res.writeHead(status, { 'Content-Type': 'application/json' }); res.end(JSON.stringify(body)); }
export function startControl(port = 0) {
  const srv = http.createServer((req, res) => {
    let body = '';
    req.on('data', c => { body += c; });
    req.on('end', () => {
      if (req.method === 'POST' && req.url === '/__mode') { Object.assign(FAKE, JSON.parse(body || '{}')); return reply(res, 200, { ok: true, mode: FAKE.mode }); }
      if (req.method === 'GET' && req.url === '/__state') return reply(res, 200, { mode: FAKE.mode, calls: FAKE.calls, last: FAKE.last, log: FAKE.log.slice(-50) });
      reply(res, 404, { error: 'not found' });
    });
  });
  return new Promise(r => srv.listen(port, '127.0.0.1', () => r(srv)));
}
