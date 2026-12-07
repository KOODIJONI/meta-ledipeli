export function HealthPanel({ health, maxHealth }) {
  if (health === undefined || health === null) return null

  const currentHealth = Math.max(0, Number(health) || 0)
  const maximumHealth = Math.max(
    currentHealth,
    Number(maxHealth) || currentHealth,
  )

  return (
    <section className="health-panel" aria-label="Health">
      {Array.from({ length: maximumHealth }, (_, index) => (
        <span
          className={index < currentHealth ? 'health-heart' : 'health-heart lost'}
          key={index}
          aria-hidden="true"
        >
          {index < currentHealth ? '♥' : '💔'}
        </span>
      ))}
    </section>
  )
}
