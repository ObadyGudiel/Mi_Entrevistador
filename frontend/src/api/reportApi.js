const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export async function getReports() {
  const response = await fetch(`${API_URL}/reports`)

  if (!response.ok) {
    const error = await response.json()
    throw new Error(error.detail || 'Error al obtener reportes')
  }

  return await response.json()
}

export async function generateReport(interviewId) {
  const response = await fetch(`${API_URL}/reports/generate/${interviewId}`, {
    method: 'POST'
  })

  if (!response.ok) {
    const error = await response.json()
    throw new Error(error.detail || 'Error al generar reporte')
  }

  return await response.json()
}

export async function getReport(interviewId) {
  const response = await fetch(`${API_URL}/reports/${interviewId}`)

  if (!response.ok) {
    const error = await response.json()
    throw new Error(error.detail || 'Error al obtener reporte')
  }

  return await response.json()
}

export async function deleteReport(reportId) {
  const response = await fetch(`${API_URL}/reports/${reportId}`, {
    method: 'DELETE'
  })

  if (!response.ok) {
    const error = await response.json()
    throw new Error(error.detail || 'Error al eliminar reporte')
  }

  return await response.json()
}
