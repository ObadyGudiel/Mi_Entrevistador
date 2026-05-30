export default function AudioRecorder() {
  return (
    <div className="bg-white rounded-2xl shadow p-5">
      <h2 className="font-semibold text-lg mb-3">Grabación de respuesta</h2>
      <div className="flex gap-3">
        <button className="px-4 py-2 rounded-xl bg-slate-900 text-white">Iniciar grabación</button>
        <button className="px-4 py-2 rounded-xl bg-slate-200">Detener</button>
      </div>
    </div>
  )
}
