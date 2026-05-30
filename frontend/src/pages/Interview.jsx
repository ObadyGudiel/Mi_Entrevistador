import { useEffect, useRef, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { startInterview, sendAnswer, getInterview } from '../api/interviewApi.js'
import { transcribeAudio } from '../api/audioApi.js'
import { generateReport } from '../api/reportApi.js'
import { callCandidate } from '../api/twilioApi.js'

export default function Interview() {
  const { id } = useParams()
  const navigate = useNavigate()

  const mediaRecorderRef = useRef(null)
  const audioChunksRef = useRef([])

  const [currentQuestion, setCurrentQuestion] = useState(null)
  const [transcription, setTranscription] = useState('')
  const [recording, setRecording] = useState(false)
  const [loading, setLoading] = useState(false)
  const [finished, setFinished] = useState(false)
  const [candidatePhone, setCandidatePhone] = useState('')
  const [calling, setCalling] = useState(false)
  const [twilioCallInProgress, setTwilioCallInProgress] = useState(false)

  useEffect(() => {
    async function loadInterview() {
      try {
        setLoading(true)

        const data = await startInterview(id)

        setCurrentQuestion(data.question)

        setTimeout(() => {
          speakText(data.question.question_text)
        }, 500)
      } catch (error) {
        console.error(error)
        alert('No se pudo iniciar la entrevista. Revisa que el backend esté corriendo.')
      } finally {
        setLoading(false)
      }
    }

    loadInterview()
  }, [id])

  useEffect(() => {
    if (!twilioCallInProgress) return

    const intervalId = setInterval(async () => {
      try {
        const data = await getInterview(id)
        const interview = data.interview || {}
        const status = data.status || interview.status
        const reportGenerated = data.report_generated || interview.report_generated

        if (
          reportGenerated ||
          status === 'finished' ||
          status === 'report_generated'
        ) {
          clearInterval(intervalId)
          setTwilioCallInProgress(false)
          navigate(`/reports/${id}`)
        }
      } catch (error) {
        console.error(error)
      }
    }, 5000)

    return () => clearInterval(intervalId)
  }, [id, navigate, twilioCallInProgress])

  const speakText = (text) => {
    if (!text) return

    if (!window.speechSynthesis) {
      alert('Tu navegador no soporta voz automática.')
      return
    }

    window.speechSynthesis.cancel()

    const utterance = new SpeechSynthesisUtterance(text)
    utterance.lang = 'es-ES'
    utterance.rate = 0.95
    utterance.pitch = 1

    window.speechSynthesis.speak(utterance)
  }

  const startRecording = async () => {
  try {
    setTranscription('')
    audioChunksRef.current = []

    const stream = await navigator.mediaDevices.getUserMedia({ audio: true })

    const mediaRecorder = new MediaRecorder(stream)

    mediaRecorder.ondataavailable = (event) => {
      if (event.data && event.data.size > 0) {
        audioChunksRef.current.push(event.data)
      }
    }

    mediaRecorder.onstop = async () => {
      const audioBlob = new Blob(audioChunksRef.current, {
        type: 'audio/webm'
      })

      audioChunksRef.current = []

      stream.getTracks().forEach((track) => track.stop())

      await sendAudioToBackend(audioBlob)
    }

    mediaRecorderRef.current = mediaRecorder
    mediaRecorder.start()
    setRecording(true)
  } catch (error) {
    console.error(error)
    alert('No se pudo acceder al micrófono. Revisa los permisos del navegador.')
  }
}

  const stopRecording = () => {
  if (mediaRecorderRef.current && recording) {
    mediaRecorderRef.current.stop()
    setRecording(false)
  }
}

  const sendAudioToBackend = async (audioBlob) => {
    try {
      setLoading(true)

      const data = await transcribeAudio(audioBlob)

      setTranscription(data.transcription)
    } catch (error) {
      console.error(error)
      alert('No se pudo transcribir el audio.')
    } finally {
      setLoading(false)
    }
  }

  const sendResponse = async () => {
    try {
      if (!currentQuestion) {
        alert('No hay pregunta actual.')
        return
      }

      if (!transcription.trim()) {
        alert('Primero graba una respuesta o escribe una respuesta manualmente.')
        return
      }

      setLoading(true)

      const data = await sendAnswer(id, {
        question_id: currentQuestion.question_id,
        transcription: transcription
      })

      if (data.finished) {
        setFinished(true)
        setCurrentQuestion(null)
      } else {
        setCurrentQuestion(data.next_question)

        setTimeout(() => {
          speakText(data.next_question.question_text)
        }, 500)
      }

      setTranscription('')
    } catch (error) {
      console.error(error)
      alert('No se pudo enviar la respuesta.')
    } finally {
      setLoading(false)
    }
  }

  const callCandidateByPhone = async () => {
    try {
      if (!candidatePhone.trim()) {
        alert('Ingresa el numero telefonico del candidato.')
        return
      }

      setCalling(true)

      await callCandidate(id, candidatePhone.trim())

      setTwilioCallInProgress(true)
      alert('Llamada iniciada correctamente.')
    } catch (error) {
      console.error(error)
      alert(error.message || 'No se pudo iniciar la llamada.')
    } finally {
      setCalling(false)
    }
  }

  const finishInterview = async () => {
    try {
      setLoading(true)

      await generateReport(id)

      navigate(`/reports/${id}`)
    } catch (error) {
      console.error(error)
      alert('No se pudo generar el reporte final.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <main className="max-w-4xl mx-auto px-6 py-10">
      <h1 className="text-2xl font-bold mb-6">Sala de entrevista</h1>

      {loading && (
        <div className="bg-yellow-100 text-yellow-900 rounded-xl p-4 mb-5">
          Procesando...
        </div>
      )}

      {twilioCallInProgress && (
        <div className="bg-emerald-100 text-emerald-900 rounded-xl p-4 mb-5">
          Llamada en curso. Cuando finalice, el reporte se generara automaticamente.
        </div>
      )}

      <section className="bg-white rounded-2xl shadow p-5 mb-5">
        <h2 className="font-bold mb-3">Pregunta actual</h2>

        {currentQuestion ? (
          <>
            <p className="mb-4">{currentQuestion.question_text}</p>

            <button
              type="button"
              onClick={() => speakText(currentQuestion.question_text)}
              className="px-4 py-2 rounded-xl bg-slate-900 text-white"
            >
              Reproducir pregunta
            </button>
          </>
        ) : finished ? (
          <p>La entrevista ha finalizado. Puedes generar el reporte.</p>
        ) : (
          <p>Pregunta generada por la IA aparecerá aquí.</p>
        )}
      </section>

      {!finished && (
        <section className="bg-white rounded-2xl shadow p-5 mb-5">
          <h2 className="font-bold mb-3">Llamada telefonica</h2>

          <div className="flex flex-col sm:flex-row gap-3">
            <input
              type="tel"
              value={candidatePhone}
              onChange={(e) => setCandidatePhone(e.target.value)}
              placeholder="+50212345678"
              className="flex-1 border rounded-xl px-4 py-3"
            />

            <button
              type="button"
              onClick={callCandidateByPhone}
              disabled={calling || loading}
              className="px-5 py-3 rounded-xl bg-emerald-700 text-white disabled:bg-slate-400"
            >
              {calling ? 'Llamando...' : 'Llamar candidato'}
            </button>
          </div>
        </section>
      )}

      {!finished && (
        <section className="bg-white rounded-2xl shadow p-5 mb-5">
          <h2 className="font-bold mb-3">Grabación de respuesta</h2>

          <div className="flex gap-3">
            <button
              type="button"
              onClick={startRecording}
              disabled={recording || loading}
              className="px-4 py-2 rounded-xl bg-blue-700 text-white disabled:bg-slate-400"
            >
              {recording ? 'Grabando...' : 'Iniciar grabación'}
            </button>

            <button
              type="button"
              onClick={stopRecording}
              disabled={!recording}
              className="px-4 py-2 rounded-xl bg-red-600 text-white disabled:bg-slate-300 disabled:text-slate-500"
            >
              Detener
            </button>
          </div>
        </section>
      )}

      {!finished && (
        <section className="bg-white rounded-2xl shadow p-5 mb-5">
          <h2 className="font-bold mb-3">Transcripción</h2>

          <textarea
            className="w-full border rounded-xl p-4 min-h-32"
            placeholder="La transcripción aparecerá aquí. También puedes escribir manualmente para probar."
            value={transcription}
            onChange={(e) => setTranscription(e.target.value)}
          />

          <button
            type="button"
            onClick={sendResponse}
            disabled={loading || !currentQuestion}
            className="mt-4 px-5 py-3 rounded-xl bg-blue-700 text-white disabled:bg-slate-400"
          >
            Enviar respuesta
          </button>
        </section>
      )}

      {finished && (
        <section className="bg-white rounded-2xl shadow p-5 text-center">
          <h2 className="text-xl font-bold mb-3">Entrevista finalizada</h2>

          <p className="text-slate-600 mb-5">
            Ya puedes generar el reporte final del candidato.
          </p>

          <button
            type="button"
            onClick={finishInterview}
            disabled={loading}
            className="px-5 py-3 rounded-xl bg-green-700 text-white disabled:bg-slate-400"
          >
            Generar reporte final
          </button>
        </section>
      )}
    </main>
  )
}
