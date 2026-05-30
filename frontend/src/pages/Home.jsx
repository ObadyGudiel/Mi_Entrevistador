import { Link } from 'react-router-dom'

export default function Home() {
  return (
    <main className="max-w-5xl mx-auto px-6 py-12">
      <section className="bg-white rounded-2xl shadow p-8">
        <h1 className="text-3xl font-bold mb-3">Entrevista por llamada</h1>
        <p className="text-slate-700 mb-6">
          Sistema de entrevistas técnicas por voz usando CV, descripción del puesto, RAG, LangGraph, AssemblyAI y Cartesia.
        </p>
        <Link to="/new" className="inline-block px-5 py-3 rounded-xl bg-slate-900 text-white">
          Crear nueva entrevista
        </Link>
      </section>
    </main>
  )
}
