import AudioRecorder from './AudioRecorder.jsx'
import TranscriptPanel from './TranscriptPanel.jsx'
import QuestionCard from './QuestionCard.jsx'

export default function InterviewRoom() {
  return (
    <div className="grid gap-6">
      <QuestionCard question="Pregunta generada por la IA aparecerá aquí." />
      <AudioRecorder />
      <TranscriptPanel transcription="La transcripción aparecerá aquí." />
    </div>
  )
}
