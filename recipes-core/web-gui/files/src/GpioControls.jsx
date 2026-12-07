export function GpioControls({ controls }) {
  const entries = controls && typeof controls === 'object'
    ? Object.entries(controls)
    : []

  if (entries.length === 0) return null

  return (
    <section className="gpio-controls" aria-label="GPIO controls">
      {entries.map(([button, action]) => (
        <article className="gpio-control" key={button}>
          <span className="gpio-button">{button.replace('button_', 'Button ')}</span>
          <span>{String(action)}</span>
        </article>
      ))}
    </section>
  )
}
