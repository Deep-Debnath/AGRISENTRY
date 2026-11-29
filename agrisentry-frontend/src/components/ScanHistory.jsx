import { useEffect, useState } from 'react'

export default function ScanHistory() {
  const [scans, setScans] = useState([])
  const [message, setMessage] = useState('Loading...')

  useEffect(() => {
    fetch('http://localhost:8000/scans')
      .then((res) => {
        if (!res.ok) throw new Error()
        return res.json()
      })
      .then((data) => {
        setScans(data)
        setMessage(data.length ? '' : 'No scans yet.')
      })
      .catch(() => setMessage('Could not load history. Is the backend running?'))
  }, [])

  return (
    <section className="space-y-3">
      <h2 className="text-lg font-semibold">Scan history</h2>
      {message && <p className="text-sm text-gray-500">{message}</p>}
      {scans.map((s) => (
        <div key={s.id} className="rounded-2xl bg-white p-4">
          <p className="font-semibold capitalize">{s.crop} · {s.disease}</p>
          <p className="text-xs text-gray-500">
            {new Date(s.created_at.replace(' ', 'T') + 'Z').toLocaleString('en-IN')}
          </p>
          <p className="mt-1 text-sm text-gray-700">{s.advice}</p>
        </div>
      ))}
    </section>
  )
}