const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export async function transcribeAudio(audioBlob) {
  const formData = new FormData()

  const fileName = `respuesta-${Date.now()}.webm`

  formData.append('file', audioBlob, fileName)

  const response = await fetch(`${API_URL}/audio/transcribe`, {
    method: 'POST',
    body: formData
  })

  if (!response.ok) {
    throw new Error('Error al transcribir audio')
  }

  return await response.json()
}