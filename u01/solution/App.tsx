import { useRef, useState } from 'react';
import type { Approve, Piece } from './api';

type Status = 'idle' | 'running' | 'error';

export default function App() {
  const [question, setQuestion] = useState('How is my month going?');
  const [answer, setAnswer] = useState('');
  const [status, setStatus] = useState<Status>('idle');
  const [ask, setAsk] = useState<Approve | null>(null);
  const [paid, setPaid] = useState<'no' | 'sending' | 'sent' | 'failed'>('no');
  const stop = useRef<AbortController | null>(null);

  async function send() {
    stop.current?.abort();  // a second question replaces the first
    const me = stop.current = new AbortController();
    setAnswer(''); setAsk(null); setPaid('no'); setStatus('running');
    try {
      const res = await fetch('/api/chat', { method: 'POST', body: JSON.stringify({ question }), signal: me.signal });
      if (!res.ok || !res.body) throw new Error(String(res.status));
      const reader = res.body.pipeThrough(new TextDecoderStream()).getReader();
      let rest = '';
      for (;;) {
        const { value, done } = await reader.read();
        if (done) break;
        const lines = (rest + value).split('\n');
        rest = lines.pop() ?? '';  // the last line may be half a line: keep it for the next round
        for (const l of lines) {
          const p = JSON.parse(l) as Piece;
          if (p.type === 'text') setAnswer(a => a + p.text); else setAsk(p);
        }
      }
      setStatus('idle');
    } catch {
      if (stop.current === me) setStatus(me.signal.aborted ? 'idle' : 'error');  // pressing Stop is not an error
    }
  }

  async function approve(p: Approve) {
    setPaid('sending');  // the button is off from the first click
    try {
      const res = await fetch('/api/approve', { method: 'POST', body: JSON.stringify({ id: p.id }) });
      setPaid(res.ok ? 'sent' : 'failed');
    } catch { setPaid('failed'); }
  }

  return <main>
    <h1>Money helper</h1>
    <label>Question <input value={question} onChange={e => setQuestion(e.target.value)} /></label>
    <p>
      <button onClick={send} disabled={status === 'running'}>Send</button>
      {status === 'running' && <button onClick={() => stop.current?.abort()}>Stop</button>}
    </p>
    <p aria-label="Answer" aria-live="polite">{answer}</p>
    {status === 'error' && <p role="alert">The helper is busy. <button onClick={send}>Try again</button></p>}
    {ask && paid !== 'sent' && <div role="dialog" aria-label="Approve transfer">
      <p>Send <b>{ask.amount.toLocaleString('en-US')}đ</b> to <b>{ask.to}</b>?</p>
      <button disabled={paid === 'sending'} onClick={() => approve(ask)}>Approve</button>
      <button disabled={paid === 'sending'} onClick={() => setAsk(null)}>Refuse</button>
      {paid === 'failed' && <p role="alert">We could not confirm the transfer. Check your balance before trying again.</p>}
    </div>}
    {paid === 'sent' && <p>Sent.</p>}
  </main>;
}
