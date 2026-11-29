import { useEffect, useState } from 'react'

function badge(disease) {
  const d = disease.toLowerCase()
  if (d.includes('healthy')) return { label: 'Healthy', style: 'bg-green-100 text-brand' }
  if (d.includes('uncertain')) return { label: 'Retake photo', style: 'bg-gray-200 text-gray-700' }
  return { label: 'Check', style: 'bg-orange-100 text-warn' }
}

export default function Monitor() {
  const [scans, setScans] = useState([])
  const [crop, setCrop] = useState('tomato')
  const [status, setStatus] = useState('loading')

  useEffect(() => {
    fetch('http://localhost:8000/scans')
      .then((res) => {
        if (!res.ok) throw new Error()
        return res.json()
      })
      .then((data) => {
        setScans(data)
        setStatus('ready')
      })
      .catch(() => setStatus('error'))
  }, [])

  const shown = scans.filter((s) => s.crop === crop)

  return (
    <div className="space-y-4">
      <header>
        <h1 className="text-2xl font-bold">Crop monitor</h1>
        <p className="text-sm text-gray-600">Compare scan results over time.</p>
      </header>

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

      {status === 'loading' && <p>Loading...</p>}
      {status === 'error' && <p className="text-red-700">Could not load scans.</p>}
      {status === 'ready' && shown.length === 0 && <p>No {crop} scans yet.</p>}

      {shown.map((s) => {
        const b = badge(s.disease)
        return (
          <div key={s.id} className="rounded-2xl bg-white p-4">
            <div className="flex items-start justify-between gap-2">
              <p className="font-semibold capitalize">{s.disease}</p>
              <span className={`shrink-0 rounded-full px-3 py-1 text-xs font-semibold ${b.style}`}>
                {b.label}
              </span>
            </div>
            <p className="text-xs text-gray-500">
              {new Date(s.created_at.replace(' ', 'T') + 'Z').toLocaleString('en-IN')}
            </p>
          </div>
        )
      })}
    </div>
  )
}