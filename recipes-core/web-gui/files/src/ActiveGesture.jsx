import { GestureIcon } from './GestureIcon.jsx'

export function ActiveGesture({ gesture, controls }) {
  const gestureName = String(gesture ?? '').trim().toUpperCase()

  if (!gestureName || gestureName === 'UNKNOWN') return null

  const action = controls?.[gestureName]
    ?? controls?.[String(gesture).trim()]

  return (
    <section className="active-gesture">
      <span>Your gesture</span>
      <GestureIcon gesture={gestureName} />
      {action && (
        <span className="gesture-action">{String(action)}</span>
      )}
    </section>
  )
}
