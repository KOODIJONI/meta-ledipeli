export function NextPiecePanel({ piece, color }) {
  if (!Array.isArray(piece) || piece.length === 0) return null

  const rgb = Array.isArray(color)
    ? color.map((value) => Math.max(0, Math.min(255, Number(value) || 0)))
    : [255, 255, 255]
  const background = `rgb(${rgb[0] ?? 255}, ${rgb[1] ?? 255}, ${rgb[2] ?? 255})`

  return (
    <section className="next-piece-panel" aria-label="Next Tetris piece">
      <span className="next-piece-label">Next piece</span>
      <div
        className="next-piece-grid"
        style={{ gridTemplateColumns: `repeat(${piece[0]?.length ?? 4}, 18px)` }}
      >
        {piece.flatMap((row, rowIndex) =>
          row.map((cell, columnIndex) => (
            <span
              className="next-piece-cell"
              key={`${rowIndex}-${columnIndex}`}
              style={{ background: cell === 0 ? 'transparent' : background }}
              aria-hidden="true"
            />
          ))
        )}
      </div>
    </section>
  )
}
