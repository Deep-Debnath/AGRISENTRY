import { useEffect, useRef, useState } from 'react'
import { useNavigate } from 'react-router'
import ScanHistory from '../components/ScanHistory'

// Test photo for now. Change this to the rover's photo address later.
const ROVER_PHOTO_URL = '/rover-photo.jpg'

function getLocation() {
  const kolkata = { lat: 22.57, lon: 88.36, isDefault: true }
  return new Promise((resolve) => {
    if (!navigator.geolocation) return resolve(kolkata)
    navigator.geolocation.getCurrentPosition(
      (p) => resolve({ lat: p.coords.latitude, lon: p.coords.longitude, isDefault: false }),
      () => resolve(kolkata),
      { timeout: 8000 },
    )
  })
}

export default function Scan() {
  const [file, setFile] = useState(null)
  const [preview, setPreview] = useState(null)
  const [crop, setCrop] = useState('tomato')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const lastPhoto = useRef('')
  const navigate = useNavigate()

  // Check for a new rover photo every 5 seconds
  useEffect(() => {
    async function loadPhoto() {
      try {
        const res = await fetch(ROVER_PHOTO_URL, { cache: 'no-store' })
        const blob = await res.blob()
        if (!res.ok || !blob.type.startsWith('image/')) return
        const id = `${blob.size}-${res.headers.get('last-modified')}`
        if (id === lastPhoto.current) return
        lastPhoto.current = id
        setFile(new File([blob], 'rover-photo', { type: blob.type }))
        setPreview(URL.createObjectURL(blob))
        setError('')
      } catch {
        // Rover not reachable; try again on the next check
      }
    }
    loadPhoto()
    const timer = setInterval(loadPhoto, 5000)
    return () => clearInterval(timer)
  }, [])

  async function analyse() {
    setLoading(true)
    setError('')
    try {
      const { lat, lon, isDefault } = await getLocation()
      const form = new FormData()
      form.append('file', file)
      form.append('crop', crop)
      form.append('lat', lat)
      form.append('lon', lon)

      const res = await fetch('http://localhost:8000/analyze', { method: 'POST', body: form })
      if (!res.ok) throw new Error()
      const result = await res.json()
      navigate('/report', { state: { result, crop, preview, isDefault } })
    } catch {
      setError('Analysis failed. Check that the backend is running and try again.')
      setLoading(false)
    }
  }

  return (
    <div className="space-y-6">
      <h1 className="text-3xl font-bold">New scan</h1>

      <div className="grid items-start gap-6 lg:grid-cols-5">
        <div className="space-y-4 rounded-2xl bg-white p-5 lg:col-span-3">
          <div className="flex h-80 items-center justify-center overflow-hidden rounded-2xl bg-green-950 text-white">
            {preview
              ? <img src={preview} alt="Leaf captured by rover" className="h-full w-full object-contain" />
              : <p className="text-sm">Waiting for rover photo...</p>}
          </div>

          <h2 className="text-lg font-semibold">Which crop is it?</h2>
          <div className="flex gap-2">
            {['tomato', 'potato'].map((c) => (
              <button key={c} onClick={() => setCrop(c)}
                className={`rounded-full border px-5 py-2 capitalize ${
                  crop === c ? 'border-brand bg-brand text-white' : 'border-gray-300 bg-white'
                }`}>
                {c}
              </button>
            ))}
          </div>

          {error && <p className="text-sm text-red-700">{error}</p>}

          <button disabled={!file || loading} onClick={analyse}
            className="w-full rounded-xl bg-brand p-4 font-semibold text-white disabled:opacity-40">
            {loading ? 'Analysing...' : 'Analyse crop →'}
          </button>
        </div>

        <div className="lg:col-span-2">
          <ScanHistory />
        </div>
      </div>
    </div>
  )
}