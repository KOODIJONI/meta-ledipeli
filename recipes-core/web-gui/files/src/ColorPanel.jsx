export function ColorPanel({ color }) {
  if (!color || typeof color !== 'object') return null

  const r = Math.max(0, Math.min(255, Number(color.r) || 0))
  const g = Math.max(0, Math.min(255, Number(color.g) || 0))
  const b = Math.max(0, Math.min(255, Number(color.b) || 0))

  return (
    <section className="color-panel" aria-label="Selected color">
      <article className="color-card">
        <span className="color-swatch" style={{ backgroundColor: `rgb(${r}, ${g}, ${b})` }} />
        <div>
          <span className="color-label">Selected color</span>
        </div>
      </article>
    </section>
  )
}
