export function ScorePanel({ score, highScore }) {
  const hasScore = score !== undefined && score !== null
  const hasHighScore = highScore !== undefined && highScore !== null

  if (!hasScore && !hasHighScore) return null

  return (
    <section className="score-panel" aria-label="Game scores">
      {hasScore && (
        <article className="score-card">
          <span className="score-label">Score</span>
          <strong className="score-value">{String(score)}</strong>
        </article>
      )}

      {hasHighScore && (
        <article className="score-card score-card-high">
          <span className="score-label">High score</span>
          <strong className="score-value">{String(highScore)}</strong>
        </article>
      )}
    </section>
  )
}
