const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export async function callCandidate(interviewId, phoneNumber) {
  const response = await fetch(`${API_URL}/twilio/call/${interviewId}`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({
      phone_number: phoneNumber
    })
  })

  if (!response.ok) {
    let error = {}

    try {
      error = await response.json()
    } catch {
      error = {}
    }

    throw new Error(error.detail || 'Error al llamar candidato')
  }

  return await response.json()
}
