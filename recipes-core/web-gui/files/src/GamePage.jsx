import { useEffect, useState } from 'react'
import { rpcClient } from './mqttRpc.js'
import { GestureControls } from './GestureControls.jsx'
import { ScorePanel } from './ScorePanel.jsx'
import { HealthPanel } from './HealthPanel.jsx'
import { GpioControls } from './GpioControls.jsx'
import { ColorPanel } from './ColorPanel.jsx'
import { NextPiecePanel } from './NextPiecePanel.jsx'

const CURRENT_GAME_TOPIC = 'game/current_game'

function GamePage() {
  const [currentGame, setCurrentGame] = useState('')
  const [gameData, setGameData] = useState(null)

  useEffect(() => {
    let unsubscribeGame = null

    const subscribeToGame = (gameName) => {
      const name = String(gameName ?? '').trim().replace(/^['"]|['"]$/g, '')
      const displayName = name.replaceAll('_', ' ').toUpperCase()

      if (!name) return

      setCurrentGame(displayName)
      unsubscribeGame?.()

      const gameTopic = `game/${name}`
      console.log('Subscribing to:', gameTopic)

      unsubscribeGame = rpcClient.subscribe(gameTopic, (gameMessage) => {
        const rawData = gameMessage.toString()

        try {
          setGameData(JSON.parse(rawData))
        } catch {
          setGameData(rawData)
        }
      })
    }

    const unsubscribeCurrentGame = rpcClient.subscribe(
      CURRENT_GAME_TOPIC,
      (message) => {
        const raw = message.toString().trim()
        let value = raw

        try {
          value = JSON.parse(raw)
        } catch {
          // Plain MQTT strings are valid.
        }

        const gameName = typeof value === 'string'
          ? value.trim()
          : value?.game ?? value?.name

        if (!gameName) {
          console.warn('Received invalid current game message:', raw)
          setCurrentGame('')
          setGameData(null)
          unsubscribeGame?.()
          unsubscribeGame = null
          return
        }

        console.log('Received current game:', gameName)
        subscribeToGame(gameName)
      },
    )

    rpcClient.call('game.status', {})
      .then((status) => subscribeToGame(status?.game))
      .catch((error) => {
        console.warn('Unable to get current game status:', error)
      })

    return () => {
      unsubscribeCurrentGame()
      unsubscribeGame?.()
    }
  }, [])

  return (
    <main>
      {currentGame && (
        <h1>{currentGame}</h1>
      )}

      <GestureControls
        controls={gameData?.gesture_controls}
        activeGesture={gameData?.gesture ?? gameData?.player?.gesture}
      />

      {(gameData?.score != null || gameData?.high_score != null) && (
        <ScorePanel
          score={gameData.score}
          highScore={gameData.high_score}
        />
      )}

      {(gameData?.health != null || gameData?.lives != null) && (
        <HealthPanel
          health={gameData.health ?? gameData.lives}
          maxHealth={gameData.max_health ?? gameData.max_lives}
        />
      )}

      {gameData?.color && (
        <ColorPanel color={gameData.color} />
      )}

      <GpioControls
        controls={gameData?.gpio_controls}
      />

      {gameData?.nextPiece && (
        <NextPiecePanel
          piece={gameData.nextPiece}
          color={gameData.nextPieceColor}
        />
      )}

      <details className="game-data">
        <summary>Raw game data</summary>
        <pre>
          {gameData ? JSON.stringify(gameData, null, 2) : 'Waiting for data...'}
        </pre>
      </details>
    </main>
  )
}

export default GamePage