import { GestureIcon } from './GestureIcon.jsx'

export function GestureControls({ controls, activeGesture }) {
  const entries = controls && typeof controls === 'object'
    ? Object.entries(controls)
    : []

  const activeName = String(activeGesture ?? 'UNKNOWN').trim().toUpperCase()

  return (
    <section className="gesture-controls">
      <h2>Gesture controls</h2>
      <div className="gesture-control-grid">
        <article className="gesture-control active">
          <GestureIcon gesture={activeName} />
          <span>Active</span>
        </article>
        {entries.map(([gesture, action]) => (
          <article className="gesture-control" key={gesture}>
            <GestureIcon gesture={gesture} />
            <span>{String(action)}</span>
          </article>
        ))}
      </div>
    </section>
  )
}
