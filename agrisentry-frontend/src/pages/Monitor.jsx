
import { useEffect, useState } from 'react'
import api from '../services/api'

function badge(diagnosis) {
  const d = (diagnosis || '').toLowerCase()

  if (d.includes('healthy')) {
    return { label: 'Healthy', style: 'bg-green-100 text-brand' }
  }

  if (!diagnosis) {
    return { label: 'Pending diagnosis', style: 'bg-gray-100 text-gray-600' }
  }

  return { label: 'Review', style: 'bg-orange-100 text-warn' }
}

export default function Monitor() {
  const [scans, setScans] = useState([])
  const [crop, setCrop] = useState('tomato')
  const [status, setStatus] = useState('loading')
  let allcrops=[];

  
useEffect(() => {
  async function loadScans() {
    try {
      setStatus('loading')

      const response = await api.get('/api/scans')

      console.log('MongoDB scan response:', response.data)

      const records = Array.isArray(response.data)
        ? response.data
        : response.data.scans
        console.log(records);

      if (!Array.isArray(records)) {
        throw new Error('Backend did not return a scan array')
      }

      setScans(records)
      setStatus('ready')
    } catch (error) {
      console.error('Failed to load scans:', error)
      setStatus('error')
    }
  }

  loadScans()
}, [])

const shown = scans.filter(
  (s) => String(s.crop || '').trim().toLowerCase() === crop
)


  

  return (
    <div className="space-y-4">
      <header>
        <h1 className="text-2xl font-bold">Crop monitor</h1>
        <p className="text-sm text-gray-600">Your actual saved crop scans.</p>
      </header>

      <div className="flex gap-2">
        {['tomato', 'potato'].map((c) => (
          <button
            key={c}
            onClick={() => setCrop(c)}
            className={`rounded-full border px-5 py-2 capitalize ${
              crop === c
                ? 'border-brand bg-brand text-white'
                : 'border-gray-300 bg-white'
            }`}
          >
            {c}
          </button>
        ))}
      </div>

      {status === 'loading' && <p>Loading scans...</p>}
      {status === 'error' && <p className="text-red-700">Could not load scans.</p>}
      {status === 'ready' && shown.length === 0 && (
        <p>No {crop} scans yet.</p>
      )}

      {shown.map((s) => {
        const b = badge(s.diagnosis)

        return (
          <div key={s.scan_id} className="rounded-2xl bg-white p-4">
            <div className="flex items-start justify-between gap-2">
              <p className="font-semibold capitalize">
                {s.diagnosis || 'Not diagnosed yet'}
              </p>
              <span className={`shrink-0 rounded-full px-3 py-1 text-xs font-semibold ${b.style}`}>
                {b.label}
              </span>
            </div>

            <p className="text-xs text-gray-500">
              {s.location} · {s.created_at
                ? new Date(s.created_at).toLocaleString('en-IN')
                : 'Date unavailable'}
            </p>
          </div>
        )
      })}
    </div>
  )
}
