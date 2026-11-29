const trend = [['29 Oct', 2], ['5 Nov', 4], ['12 Nov', 6], ['19 Nov', 9], ['Today', 12]]
const history = [
  ['Today', 'Early blight', 'Review', 'bg-orange-100 text-warn'],
  ['19 Nov', 'Possible blight', 'Watch', 'bg-orange-100 text-warn'],
  ['12 Nov', 'Minor spotting', 'Watch', 'bg-gray-100 text-gray-600'],
  ['29 Oct', 'Healthy', 'Healthy', 'bg-green-50 text-brand'],
]
const card = 'rounded-2xl border border-gray-200 bg-white p-6'
const x = (i) => 40 + i * 125
const y = (value) => 270 - value * 18

export default function Analytics() {
  return (
    <div className="space-y-6">
      <header className="flex flex-wrap items-start justify-between gap-3 border-b border-gray-200 pb-5">
        <div>
          <h1 className="text-3xl font-bold">Crop Monitor &amp; Analytics</h1>
          <p className="text-gray-500">Compare scans and track trends by plot (sample data)</p>
        </div>
        <span className="rounded-xl border border-gray-200 bg-white px-5 py-2 text-sm font-semibold text-brand">
          ● Demo account
        </span>
      </header>

      <div className="grid gap-6 lg:grid-cols-3">
        <section className={`${card} lg:col-span-2`}>
          <h2 className="text-xs font-bold text-gray-500">VISIBLE DAMAGE TREND</h2>
          <p className="mt-2 font-bold">Tomato · North plot</p>

          <svg viewBox="0 0 580 310" className="my-4 w-full text-brand" role="img"
            aria-label="Sample leaf damage rising from 2% on 29 October to 12% today">
            {[270, 198, 126, 54].map((line) => (
              <line key={line} x1="40" x2="540" y1={line} y2={line} stroke="#e5e7eb" />
            ))}
            <polyline fill="none" stroke="currentColor" strokeWidth="4"
              points={trend.map(([, v], i) => `${x(i)},${y(v)}`).join(' ')} />
            {trend.map(([day, v], i) => (
              <g key={day}>
                <circle cx={x(i)} cy={y(v)} r="6" fill="currentColor">
                  <title>{`${day}: ${v}%`}</title>
                </circle>
                <text x={x(i)} y="300" textAnchor="middle" fontSize="13" fill="#6b7280">{day}</text>
              </g>
            ))}
          </svg>

          <p className="rounded-lg bg-green-50 px-4 py-2 text-sm font-semibold text-brand">
            Trend shown from sample estimates
          </p>
        </section>

        <section className={card}>
          <h2 className="mb-4 text-xs font-bold text-gray-500">SCAN HISTORY</h2>
          <div className="space-y-5">
            {history.map(([day, finding, status, style]) => (
              <div key={day} className="flex items-center justify-between gap-3">
                <div>
                  <p className="text-sm text-gray-500">{day}</p>
                  <p className="font-bold">{finding}</p>
                </div>
                <span className={`rounded-lg px-3 py-1 text-xs font-bold ${style}`}>{status}</span>
              </div>
            ))}
          </div>
        </section>
      </div>
    </div>
  )
}