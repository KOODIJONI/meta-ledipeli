const GESTURE_EMOJIS = {
  UNKNOWN: '❔',
  OPEN: '🖐️',
  CLOSED: '✊',
  POINTING: '☝️',
  VICTORY: '✌️',
  THUMBS_UP: '👍',
  THUMBS_DOWN: '👎',
}

export function GestureIcon({ gesture }) {
  const name = String(gesture ?? 'UNKNOWN').trim().toUpperCase()
  return (
    <span className="gesture-emoji">
      {GESTURE_EMOJIS[name] ?? '❔'}
    </span>
  )
}
