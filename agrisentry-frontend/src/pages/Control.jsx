import { useState } from 'react'

const pad = [
  ['Forward', '↑', 'col-start-2'], ['Left', '←', 'col-start-1'], ['Stop', '■', ''],
  ['Right', '→', ''], ['Backward', '↓', 'col-start-2'],
]
const plants = [
  [200, 105], [420, 105], [145, 170], [365, 170], [90, 235],
  [310, 235], [530, 235], [35, 300], [255, 300], [475, 300],
]
const card = 'rounded-2xl border border-gray-200 bg-white p-6'
const heading = 'mb-4 text-xs font-bold text-gray-500'

export default function Control() {
  const [command, setCommand] = useState('Stop')
  const [speed, setSpeed] = useState(65)
  const [locked, setLocked] = useState(false)

  return (
    <div className="space-y-6">
      <header className="flex flex-wrap items-start justify-between gap-3 border-b border-gray-200 pb-5">
        <div>
          <h1 className="text-3xl font-bold">Rover Control</h1>
          <p className="text-gray-500">Manual operation · camera and driving controls</p>
        </div>
        <span className="rounded-xl border border-gray-200 bg-white px-5 py-2 text-sm font-semibold text-brand">
          ● Demo account
        </span>
      </header>

      <div className="grid items-stretch gap-6 lg:grid-cols-5">
        <section className={`${card} lg:col-span-3`}>
          <h2 className={heading}>LIVE CAMERA · PREVIEW</h2>
          <div className="relative overflow-hidden rounded-xl bg-green-950">
            <svg viewBox="0 0 560 360" className="block w-full" aria-hidden="true">
              {[60, 100, 140, 180, 220, 260, 300, 340, 380].map((y) => (
                <line key={y} x1="10" y1={y} x2="550" y2={y - 45} stroke="#4a7c59" strokeWidth="4" />
              ))}
              {plants.map(([x, y]) => (
                <ellipse key={`${x}-${y}`} cx={x} cy={y} rx="16" ry="13" fill="#5a9a52" />
              ))}
              <path d="M20 50V20H50 M510 20H540V50 M540 310V340H510 M50 340H20V310"
                fill="none" stroke="white" strokeWidth="3" />
            </svg>
            <span className="absolute bottom-4 left-4 rounded-lg bg-green-50 px-4 py-2 text-xs font-bold text-brand">
              SIMULATED PREVIEW
            </span>
          </div>
        </section>

        <section className={`${card} lg:col-span-2`}>
          <h2 className={heading}>DRIVE CONTROLS</h2>
          <div className="mx-auto grid w-52 grid-cols-3 gap-1">
            {pad.map(([name, icon, position]) => (
              <button key={name} aria-label={name} disabled={locked}
                onClick={() => setCommand(name)}
                className={`h-16 rounded-xl bg-green-50 text-2xl text-brand hover:bg-green-100 disabled:opacity-40 ${position}`}>
                {icon}
              </button>
            ))}
          </div>

          <button onClick={() => { setLocked(!locked); setCommand('Stop') }}
            className="mx-auto mt-4 block w-52 rounded-xl bg-warn py-3 text-sm font-bold text-white">
            {locked ? 'RESET' : 'EMERGENCY STOP'}
          </button>

          <label className="mt-6 block text-xs font-bold text-gray-500">
            SPEED
            <input type="range" min="0" max="100" value={speed}
              onChange={(e) => setSpeed(e.target.value)} className="mt-2 w-full accent-brand" />
          </label>
          <p className="text-sm text-gray-500">{speed}% · Last command: {command}</p>
        </section>
      </div>
    </div>
  )
}