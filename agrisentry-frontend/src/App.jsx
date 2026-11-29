import { BrowserRouter, Route, Routes } from 'react-router'
import Layout from './components/Layout'
import Home from './pages/Home'
import Control from './pages/Control'
import Scan from './pages/Scan'
import Report from './pages/Report'
import Monitor from './pages/Monitor'
import Analytics from './pages/Analytics'
import Ask from './pages/Ask'

export default function App() {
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