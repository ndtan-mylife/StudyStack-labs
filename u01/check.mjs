// Runs inside the container: type check, then a real browser uses the page as a person would. Started by check.py
import { spawn, spawnSync } from 'node:child_process';
import fs from 'node:fs';
import { chromium } from 'playwright-core';
import { log, server } from './server.mjs';

const SRC = process.env.SRC; let fails = 0;
const ok = (c, en, vi, seen) => { fails += !c; console.log(`${c ? '✓' : '✗'} ${en} / ${vi}\n    ${seen}`); };
const wait = ms => new Promise(r => setTimeout(r, ms));
const until = async (f, ms = 15000) => { for (const end = Date.now() + ms; Date.now() < end; await wait(50)) if (await f()) return true; return false; };

const tsc = dir => { fs.writeFileSync('.tsconfig.check.json', JSON.stringify({ extends: './tsconfig.json', include: [dir] })); return spawnSync('npx', ['tsc', '-p', '.tsconfig.check.json'], { encoding: 'utf8' }); };
const types = tsc(SRC);
// rename a field as a backend colleague might, in a copy: the build has to notice
fs.rmSync('.renamed', { recursive: true, force: true }); fs.cpSync(SRC, '.renamed', { recursive: true });
fs.writeFileSync('.renamed/api.ts', fs.readFileSync('.renamed/api.ts', 'utf8').replace(/\bamount\b/g, 'value'));
const renamed = tsc('.renamed').status; fs.rmSync('.renamed', { recursive: true }); fs.rmSync('.tsconfig.check.json');

server.listen(8000);
const vite = spawn('npx', ['vite', '--host', '127.0.0.1'], { stdio: 'ignore', detached: true });
let browser;
try {
  if (!await until(() => fetch('http://127.0.0.1:5173').then(r => r.ok, () => false), 60000)) { console.log('Vite did not start, nothing was checked. / Vite chưa chạy, chưa chấm gì cả.'); process.exit(2); }
  browser = await chromium.launch({ executablePath: '/usr/bin/chromium', args: ['--no-sandbox'] });
  const open = async () => { const p = await browser.newPage(); p.setDefaultTimeout(5000); await p.goto('http://127.0.0.1:5173'); await p.getByRole('button', { name: 'Send' }).waitFor({ timeout: 30000 }); return p; };
  const text = p => p.getByLabel('Answer').innerText();
  const click = (p, name) => p.getByRole('button', { name }).click({ timeout: 2500 }).then(() => true, () => false);

  let p = await open(); log.words = 0; await click(p, 'Send');
  await until(async () => (await text(p)).length > 0);
  const early = log.words;
  ok(early < 15, 'words appear while the answer is still coming', 'chữ hiện ra khi câu trả lời còn đang tới', `first words shown after ${early} of 22 had been sent`);
  const whole = await until(async () => (await text(p)).includes('if you agree'));
  await wait(700); const before = log.transfers.length, box = p.getByRole('dialog'), shown = await box.innerText().catch(() => '');
  await p.close();

  p = await open(); log.words = 0; log.stopped = 0; await click(p, 'Send'); await wait(700);
  const pressed = await click(p, 'Stop'); await wait(800); const at = log.words; await wait(700);
  ok(pressed && log.stopped === 1 && log.words === at && at < 22, 'Stop also stops the server', 'bấm Stop thì máy chủ cũng dừng', pressed ? `the server wrote ${log.words} of 22 words` : 'there is no Stop button while the answer runs');
  await p.close();

  p = await open(); await p.getByLabel('Question').fill('break'); await click(p, 'Send');
  const told = await until(() => p.getByRole('alert').isVisible().catch(() => false), 3000);
  await p.getByLabel('Question').fill('hello'); const again = told && await click(p, 'Try again') && await until(async () => (await text(p)).length > 0);
  ok(told && again, 'a busy server is explained, and trying again works', 'máy chủ bận thì nói rõ, bấm thử lại là chạy', told ? 'message shown' : 'nothing on the page says what happened');
  await p.close();

  p = await open(); log.transfers.length = 0; await click(p, 'Send'); await until(async () => (await text(p)).includes('if you agree')); await wait(700);
  const silent = log.transfers.length;
  // two clicks in the same instant, as an impatient person does
  await p.getByRole('dialog').getByRole('button', { name: 'Approve' }).evaluate(b => { b.click(); setTimeout(() => b.click(), 60); }).catch(() => {}); await wait(900);
  ok(before === 0 && silent === 0 && /Hoa/.test(shown) && /3[.,]500[.,]000/.test(shown) && log.transfers.length === 1, 'money moves once, after a box that says how much and to whom', 'tiền chỉ đi một lần, sau khi hộp duyệt nói rõ bao nhiêu và cho ai', `sent before asking: ${silent}, after a double click: ${log.transfers.length}, box: ${shown.split('\n')[0] || 'none'}`);
  ok(types.status === 0 && renamed !== 0 && whole, 'a renamed backend field breaks the build', 'backend đổi tên một trường thì build báo lỗi', types.status ? types.stdout.split('\n')[0] : renamed ? 'types are clean, and the rename was caught' : 'the rename went unnoticed: the box does not use the type');
} finally { await browser?.close(); server.closeAllConnections(); server.close(); try { process.kill(-vite.pid); } catch { /* already gone */ } }
console.log(fails ? `\n${fails} left. / Còn ${fails} việc.` : '\nPassed. / Đạt.');
process.exit(fails ? 1 : 0);
