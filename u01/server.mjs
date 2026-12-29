// A pretend AI server. You do not need to change it. POST /api/chat streams lines of JSON, POST /api/approve carries out a transfer.
import http from 'node:http';
export const log = { words: 0, stopped: 0, transfers: [] };
const TEXT = 'You spent 1,200,000đ on food this month. Rent is due on Friday. I can send it to Hoa now if you agree.'.split(' ');
const wait = ms => new Promise(r => setTimeout(r, ms));
export const server = http.createServer(async (req, res) => {
  let body = ''; for await (const c of req) body += c;
  const send = (code, o) => { res.writeHead(code, { 'Content-Type': 'application/json' }); res.end(JSON.stringify(o)); };
  if (req.url === '/api/approve') { log.transfers.push(JSON.parse(body)); await wait(400); return send(200, { ok: true }); }
  if (req.url !== '/api/chat') return send(404, {});
  const { question } = JSON.parse(body);
  if (question === 'break') return send(503, { error: 'busy' });
  let open = true; res.on('close', () => { if (!res.writableEnded) { open = false; log.stopped++; } });
  res.writeHead(200, { 'Content-Type': 'application/x-ndjson' });
  for (const w of TEXT) { if (!open) return; log.words++; res.write(JSON.stringify({ type: 'text', text: w + ' ' }) + '\n'); await wait(120); }  // each word costs money
  res.end(JSON.stringify({ type: 'approve', id: 'T1', to: 'Hoa', amount: 3500000 }) + '\n');
});
if (process.argv[1].endsWith('server.mjs')) server.listen(8000);
