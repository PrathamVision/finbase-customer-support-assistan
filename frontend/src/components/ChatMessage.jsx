export default function ChatMessage({ role, text, sources = [], grounded }) {
  return (
    <article className={`msg ${role} ${grounded === false ? 'unknown' : ''}`}>
      <p>{text}</p>
      {sources.map(s => (
        <details key={s.ref}>
          <summary>[{s.ref}] {s.document}, page {s.page}: {s.section}</summary>
          {s.policy && <small>Policy: {s.policy}</small>}
          <small>Relevance: {s.score}</small>
          <blockquote>{s.excerpt}</blockquote>
        </details>
      ))}
    </article>
  )
}
