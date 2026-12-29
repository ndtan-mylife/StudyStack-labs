import { useState } from 'react';
import type { Approve, Piece } from './api';

export default function App() {
  const [question, setQuestion] = useState('How is my month going?');
  const [answer, setAnswer] = useState('');
  const [ask, setAsk] = useState<Approve | null>(null);

  async function send() {
    setAnswer(''); setAsk(null);
    // TODO task 3: the server may answer 503. Say so in an element with role="alert" and offer a "Try again" button
    const res = await fetch('/api/chat', { method: 'POST', body: JSON.stringify({ question }) });
    // TODO task 1: this waits for the whole answer. Read res.body piece by piece; one line may arrive in two halves
    const lines = (await res.text()).trim().split('\n').map(l => JSON.parse(l) as Piece);
    for (const p of lines) {
      if (p.type === 'text') setAnswer(a => a + p.text);
      else approve(p);  // TODO task 4: money leaves without asking. Show a box first
    }
  }

  // TODO task 2: a "Stop" button while the answer is running. Hiding the text is not enough: the server must stop too

  async function approve(p: Approve) {
    setAsk(p);
    await fetch('/api/approve', { method: 'POST', body: JSON.stringify({ id: p.id }) });
  }

  return <main>
    <h1>Money helper</h1>
    <label>Question <input value={question} onChange={e => setQuestion(e.target.value)} /></label>
    <p><button onClick={send}>Send</button></p>
    <p aria-label="Answer">{answer}</p>
    {ask && <p>Sent.</p>}
  </main>;
}
