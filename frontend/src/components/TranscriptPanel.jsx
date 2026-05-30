export default function TranscriptPanel({ transcription }) {
  return (
    <div className="bg-white rounded-2xl shadow p-5">
      <h2 className="font-semibold text-lg mb-2">Transcripción</h2>
      <p className="text-slate-700">{transcription}</p>
    </div>
  )
}
