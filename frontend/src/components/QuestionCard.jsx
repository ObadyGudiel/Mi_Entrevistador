export default function QuestionCard({ question }) {
  return (
    <div className="bg-white rounded-2xl shadow p-5">
      <h2 className="font-semibold text-lg mb-2">Pregunta actual</h2>
      <p className="text-slate-800">{question}</p>
    </div>
  )
}
