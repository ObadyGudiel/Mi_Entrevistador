import { Routes, Route } from 'react-router-dom'
import Navbar from './components/Navbar.jsx'
import Home from './pages/Home.jsx'
import NewInterview from './pages/NewInterview.jsx'
import Interview from './pages/Interview.jsx'
import Reports from './pages/Reports.jsx'

export default function App() {
  return (
    <div className="min-h-screen bg-slate-100 text-slate-900">
      <Navbar />

      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/new" element={<NewInterview />} />
        <Route path="/new-interview" element={<NewInterview />} />
        <Route path="/interview/:id" element={<Interview />} />
        <Route path="/reports" element={<Reports />} />
        <Route path="/reports/:id" element={<Reports />} />
      </Routes>
    </div>
  )
}