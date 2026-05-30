import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import ReportView from '../components/ReportView.jsx'
import { deleteReport, getReport, generateReport, getReports } from '../api/reportApi.js'

export default function Reports() {
  const { id } = useParams()

  const [report, setReport] = useState(null)
  const [reports, setReports] = useState([])
  const [loading, setLoading] = useState(false)
  const [errorMessage, setErrorMessage] = useState('')
  const [deletingReportId, setDeletingReportId] = useState(null)

  useEffect(() => {
    async function loadReportData() {
      try {
        setLoading(true)
        setErrorMessage('')

        if (id) {
          try {
            const data = await getReport(id)
            setReport(data.report)
          } catch {
            const generated = await generateReport(id)
            setReport(generated.report)
          }
        } else {
          const data = await getReports()
          setReports(data.reports || [])
        }
      } catch (error) {
        console.error(error)
        setErrorMessage(error.message || 'No se pudo cargar el reporte.')
      } finally {
        setLoading(false)
      }
    }

    loadReportData()
  }, [id])

  async function handleDeleteReport(item) {
    const reportId = item.id || item.interview_id
    const shouldDelete = window.confirm('Deseas eliminar este reporte?')

    if (!shouldDelete) {
      return
    }

    try {
      setDeletingReportId(reportId)
      setErrorMessage('')
      await deleteReport(reportId)
      setReports((currentReports) =>
        currentReports.filter((reportItem) => {
          const currentReportId = reportItem.id || reportItem.interview_id
          return currentReportId !== reportId
        })
      )
    } catch (error) {
      console.error(error)
      setErrorMessage(error.message || 'No se pudo eliminar el reporte.')
    } finally {
      setDeletingReportId(null)
    }
  }

  return (
    <main className="max-w-5xl mx-auto px-6 py-10">
      {loading && (
        <div className="bg-yellow-100 text-yellow-900 rounded-xl p-4 mb-5">
          Generando o cargando reporte...
        </div>
      )}

      {errorMessage && (
        <div className="bg-red-100 text-red-800 rounded-xl p-4 mb-5">
          {errorMessage}
        </div>
      )}

      {!loading && !errorMessage && !id && (
        <section className="bg-white rounded-2xl shadow p-6">
          <h1 className="text-2xl font-bold mb-5">Reportes guardados</h1>

          {reports.length > 0 ? (
            <div className="grid gap-4">
              {reports.map((item) => (
                <div
                  key={item.id || `${item.interview_id}-${item.created_at}`}
                  className="border rounded-xl p-4 bg-slate-50 grid gap-3 md:grid-cols-7 md:items-center"
                >
                  <div>
                    <p className="text-xs text-slate-500">Reporte</p>
                    <p className="font-bold">{item.id || '-'}</p>
                  </div>

                  <div>
                    <p className="text-xs text-slate-500">Entrevista</p>
                    <p className="font-bold">{item.interview_id}</p>
                  </div>

                  <div className="md:col-span-2">
                    <p className="text-xs text-slate-500">Candidato</p>
                    <p className="font-bold">{item.candidate_name || 'Sin nombre'}</p>
                  </div>

                  <div>
                    <p className="text-xs text-slate-500">Puesto</p>
                    <p className="font-bold">{item.position_title || 'Sin puesto'}</p>
                  </div>

                  <div>
                    <p className="text-xs text-slate-500">Puntaje</p>
                    <p className="font-bold">{item.final_score}</p>
                  </div>

                  <div className="grid gap-2">
                    <p className="text-sm">{item.recommendation}</p>
                    <p className="text-xs text-slate-500">{item.created_at}</p>
                    <Link
                      to={`/reports/${item.interview_id}`}
                      className="px-3 py-2 rounded-xl bg-blue-700 text-white text-center"
                    >
                      Ver detalle
                    </Link>
                    <button
                      type="button"
                      onClick={() => handleDeleteReport(item)}
                      disabled={deletingReportId === (item.id || item.interview_id)}
                      className="px-3 py-2 rounded-xl bg-red-600 text-white text-center disabled:opacity-60"
                    >
                      {deletingReportId === (item.id || item.interview_id)
                        ? 'Eliminando...'
                        : 'Eliminar reporte'}
                    </button>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-slate-600">No hay reportes guardados.</p>
          )}
        </section>
      )}

      {!loading && !errorMessage && id && report && (
        <ReportView report={report} />
      )}
    </main>
  )
}
