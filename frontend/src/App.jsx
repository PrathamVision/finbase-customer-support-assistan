import { useEffect, useRef, useState } from 'react'
import ChatMessage from './components/ChatMessage'
import { ask } from './services/api'

const TOPICS = {
  'Fixed deposits': 'What is the minimum FD deposit?',
  'UPI and refunds': 'When is a failed UPI payment reversed?',
  'Credit cards': 'What is the Neo credit card cashback?',
  'Savings account': 'Is the savings account zero balance?',
  'Personal loans': 'What are the foreclosure charges?',
  'KYC and security': 'Which documents are accepted for KYC?',
}
const newId = () => Math.random().toString(36).slice(2)

export default function App() {
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [id, setId] = useState(newId)
  const end = useRef(null)
  useEffect(() => { end.current?.scrollIntoView({ behavior: 'smooth' }) }, [messages, busy])

  async function send(text) {
    const question = text.trim()
    if (!question || busy) return
    setMessages(m => [...m, { role: 'user', text: question }])
    setInput(''); setError(''); setBusy(true)
    try {
      const r = await ask(question, id)
      setMessages(m => [...m, { role: 'bot', text: r.answer, sources: r.sources, grounded: r.grounded }])
    } catch (e) {
      setError(e.message); setInput(question)
    } finally { setBusy(false) }
  }

  return (
    <div className="app">
      <header>
        <h1>FinBase Support</h1>
        <button disabled={busy} onClick={() => { setMessages([]); setId(newId()); setError('') }}>New chat</button>
      </header>
      <nav>{Object.entries(TOPICS).map(([name, q]) => <button key={name} disabled={busy} onClick={() => send(q)}>{name}</button>)}</nav>
      <main aria-live="polite">
        {!messages.length && <p className="empty">Ask about FinBase products, charges or policies. Every answer shows the page it came from.</p>}
        {messages.map((m, i) => <ChatMessage key={i} {...m} />)}
        {busy && <p className="empty">Checking the policy documents…</p>}
        <div ref={end} />
      </main>
      {error && <p className="error" role="alert">{error}</p>}
      <form onSubmit={e => { e.preventDefault(); send(input) }}>
        <input value={input} maxLength={500} aria-label="Your question" placeholder="Type your question" onChange={e => setInput(e.target.value)} />
        <button disabled={busy || !input.trim()}>Send</button>
      </form>
    </div>
  )
}
