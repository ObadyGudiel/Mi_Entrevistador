export default function ReportView({ report }) {
  if (!report) {
    return (
      <div className="bg-white rounded-2xl shadow p-6">
        <p>No hay reporte disponible.</p>
      </div>
    )
  }

  return (
    <div className="bg-white rounded-2xl shadow p-6 grid gap-6">
      <div>
        <h1 className="text-3xl font-bold">Reporte final del candidato</h1>
        <p className="text-slate-500 mt-2">
          Evaluación generada por el sistema de entrevista técnica con IA.
        </p>
      </div>

      <div className="grid md:grid-cols-2 gap-4">
        <div className="border rounded-xl p-4">
          <p className="text-sm text-slate-500">Candidato</p>
          <p className="font-bold text-lg">{report.candidate_name}</p>
        </div>

        <div className="border rounded-xl p-4">
          <p className="text-sm text-slate-500">Puesto aplicado</p>
          <p className="font-bold text-lg">{report.position}</p>
        </div>
      </div>

      <div className="grid md:grid-cols-3 gap-4">
        <div className="border rounded-xl p-4 text-center">
          <p className="text-sm text-slate-500">Puntaje técnico</p>
          <p className="text-4xl font-bold text-blue-700">
            {report.technical_score}
          </p>
          <p className="text-sm text-slate-500">/ 100</p>
        </div>

        <div className="border rounded-xl p-4 text-center">
          <p className="text-sm text-slate-500">Comunicación</p>
          <p className="text-4xl font-bold text-green-700">
            {report.communication_score}
          </p>
          <p className="text-sm text-slate-500">/ 100</p>
        </div>

        <div className="border rounded-xl p-4 text-center">
          <p className="text-sm text-slate-500">Resolución</p>
          <p className="text-4xl font-bold text-purple-700">
            {report.problem_solving_score}
          </p>
          <p className="text-sm text-slate-500">/ 100</p>
        </div>
      </div>

      <div className="border rounded-xl p-4 bg-slate-50">
        <p className="text-sm text-slate-500">Recomendación final</p>
        <p className="text-2xl font-bold">{report.recommendation}</p>
      </div>

      <div className="grid md:grid-cols-2 gap-4">
        <div className="border rounded-xl p-4">
          <h2 className="font-bold mb-3">Fortalezas</h2>
          <ul className="list-disc pl-5 space-y-1">
            {report.strengths?.map((item, index) => (
              <li key={index}>{item}</li>
            ))}
          </ul>
        </div>

        <div className="border rounded-xl p-4">
          <h2 className="font-bold mb-3">Debilidades</h2>
          <ul className="list-disc pl-5 space-y-1">
            {report.weaknesses?.map((item, index) => (
              <li key={index}>{item}</li>
            ))}
          </ul>
        </div>
      </div>

      <div className="border rounded-xl p-4">
        <h2 className="font-bold mb-3">Resumen general</h2>
        <p className="text-slate-700">{report.summary}</p>
      </div>

      <div className="border rounded-xl p-4">
        <h2 className="font-bold mb-3">Preguntas y respuestas</h2>

        {report.questions?.length > 0 ? (
          <div className="grid gap-4">
            {report.questions.map((question, index) => {
              const answer = report.answers?.find(
                (item) => item.question_id === question.question_id
              )

              return (
                <div key={index} className="border rounded-xl p-4 bg-slate-50">
                  <p className="font-bold">
                    Pregunta {index + 1}: {question.question_text}
                  </p>

                  <p className="mt-2">
                    <strong>Respuesta:</strong>{' '}
                    {answer?.transcription || 'Sin respuesta registrada'}
                  </p>

                  {answer && (
                    <>
                      <p className="mt-2">
                        <strong>Puntaje:</strong> {answer.score}
                      </p>

                      <p className="mt-2 text-slate-600">
                        <strong>Retroalimentación:</strong> {answer.feedback}
                      </p>
                    </>
                  )}
                </div>
              )
            })}
          </div>
        ) : (
          <p className="text-slate-500">
            No hay preguntas registradas.
          </p>
        )}
      </div>
    </div>
  )
}