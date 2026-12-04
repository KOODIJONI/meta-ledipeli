import { Link, Route, Routes } from 'react-router-dom'
import GameSimulator from './GameSimulator.jsx'
import Settings from './Settings.jsx'
import GamePage from './GamePage.jsx'
function App() {
  return (
    <div className="app-shell">
      <Routes>
        <Route path="/" element={<GamePage />} />

        <Route path="/simulator" element={<GameSimulator />} />
        <Route path="/settings" element={<Settings />} />
      </Routes>
    </div>
  )
}

export default App