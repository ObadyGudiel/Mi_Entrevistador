import { Link } from 'react-router-dom'

export default function Navbar() {
  return (
    <nav className="bg-white border-b border-slate-200 px-6 py-4 flex items-center justify-between">
      <Link to="/" className="font-bold text-xl">AI Technical Interviewer</Link>
      <div className="flex gap-4 text-sm">
        <Link to="/new">Nueva entrevista</Link>
        <Link to="/reports">Reportes</Link>
      </div>
    </nav>
  )
}
