const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export async function startInterview(interviewId) {
  const response = await fetch(`${API_URL}/interviews/start/${interviewId}`, {
    method: 'POST'
  })

  if (!response.ok) {
    throw new Error('Error al iniciar entrevista')
  }

  return await response.json()
}

export async function getInterview(interviewId) {
  const response = await fetch(`${API_URL}/interviews/${interviewId}`)

  if (!response.ok) {
    throw new Error('Error al obtener entrevista')
  }

  return await response.json()
}

export async function sendAnswer(interviewId, data) {
  const response = await fetch(`${API_URL}/interviews/answer/${interviewId}`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    },
    body: JSON.stringify(data)
  })

  if (!response.ok) {
    throw new Error('Error al enviar respuesta')
  }

  return await response.json()
}

export async function createInterview(data) {
  const response = await fetch(`${API_URL}/interviews/create`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    },
    body: JSON.stringify(data)
  })

  if (!response.ok) {
    throw new Error('Error al crear entrevista')
  }

  return await response.json()
}
