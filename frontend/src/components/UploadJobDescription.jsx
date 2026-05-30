export default function UploadJobDescription({ onFileChange }) {
  return (
    <div className="bg-white rounded-2xl shadow p-5">
      <h2 className="font-semibold text-lg mb-2">Subir descripción del puesto</h2>
      <input type="file" accept=".pdf,.docx,.txt" onChange={(e) => onFileChange(e.target.files[0])} />
    </div>
  )
}
