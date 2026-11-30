
import { BrowserRouter, Route, Routes } from 'react-router'
import { useEffect } from 'react'

import Layout from './components/Layout'
import Home from './pages/Home'
import Control from './pages/Control'
import Scan from './pages/Scan'
import Report from './pages/Report'
import Monitor from './pages/Monitor'
import Analytics from './pages/Analytics'
import Ask from './pages/Ask'

import api from './services/api'

export default function App() {
  useEffect(() => {
    api.get('/health')
      .then((response) => {
        console.log('AGRISENTRY Backend Connected:', response.data)
      })
      .catch((error) => {
        console.error('Backend Connection Failed:', error)
      })
  }, [])

  return (
    <BrowserRouter>
      <Routes>
        <Route element={<Layout />}>
          <Route path="/" element={<Home />} />
          <Route path="/control" element={<Control />} />
          <Route path="/scan" element={<Scan />} />
          <Route path="/report" element={<Report />} />
          <Route path="/monitor" element={<Monitor />} />
          <Route path="/analytics" element={<Analytics />} />
          <Route path="/ask" element={<Ask />} />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}
