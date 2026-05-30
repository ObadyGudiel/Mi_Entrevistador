import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import UploadCV from '../components/UploadCV.jsx'
import { createInterview } from '../api/interviewApi.js'
import { uploadCV } from '../api/documentApi.js'

export default function NewInterview() {
  const navigate = useNavigate()

  const [candidateName, setCandidateName] = useState('')
  const [positionTitle, setPositionTitle] = useState('')
  const [cvFile, setCvFile] = useState(null)
  const [loading, setLoading] = useState(false)

  const handleStartInterview = async () => {
    try {
      if (!candidateName || !positionTitle || !cvFile) {
        alert('Debes llenar el nombre, puesto y CV.')
        return
      }

      setLoading(true)

      const interview = await createInterview({
        candidate_name: candidateName,
        position_title: positionTitle,
        level: 'Junior'
      })

      const interviewId = interview.interview_id

      await uploadCV(interviewId, cvFile)

      navigate(`/interview/${interviewId}`)
    } catch (error) {
      console.error('Error iniciando entrevista:', error)
      alert('No se pudo iniciar la entrevista. Revisa que el backend este corriendo y que las rutas existan.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <main className="max-w-5xl mx-auto px-6 py-10 grid gap-6">
      <div className="bg-white rounded-2xl shadow p-5">
        <h1 className="text-2xl font-bold mb-4">Nueva entrevista</h1>

        <div className="grid gap-4 md:grid-cols-2">
          <input
            className="border rounded-xl px-4 py-3"
            placeholder="Nombre del candidato"
            value={candidateName}
            onChange={(e) => setCandidateName(e.target.value)}
          />

          <input
            className="border rounded-xl px-4 py-3"
            placeholder="Puesto aplicado"
            value={positionTitle}
            onChange={(e) => setPositionTitle(e.target.value)}
          />
        </div>
      </div>

      <UploadCV onFileChange={setCvFile} />

      <button
        type="button"
        onClick={handleStartInterview}
        disabled={loading}
        className="px-5 py-3 rounded-xl bg-slate-900 text-white disabled:bg-slate-500"
      >
        {loading ? 'Procesando CV...' : 'Procesar CV e iniciar entrevista'}
      </button>
    </main>
  )
}
