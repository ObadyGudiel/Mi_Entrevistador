import axios from 'axios'

const API_URL = import.meta.env.VITE_API_URL

export async function uploadCV(interviewId, file) {
  const formData = new FormData()
  formData.append('interview_id', interviewId)
  formData.append('file', file)
  const response = await axios.post(`${API_URL}/documents/upload-cv`, formData)
  return response.data
}

export async function uploadJobDescription(interviewId, file) {
  const formData = new FormData()
  formData.append('interview_id', interviewId)
  formData.append('file', file)
  const response = await axios.post(`${API_URL}/documents/upload-job`, formData)
  return response.data
}
