import { Link } from 'react-router'

const activity = [
  ['Scan complete', 'North plot · 14:32'],
  ['Report generated', 'Tomato · 14:34'],
  ['Operator note', 'Recheck in 3 days'],
]
const conditions = [
  ['TEMP', '27°C', ''],
  ['HUMIDITY', '82%', ''],
  ['RAIN', '12 mm', 'Next 48 h'],
]
const findings = [
  ['Tomato · North plot', 'Early blight suspected', 'Today'],
  ['Rice · East plot', 'Healthy', '5 days ago'],
  ['Tomato · West plot', 'Needs review', 'Yesterday'],
]
const card = 'rounded-2xl border border-gray-200 bg-white p-6'
const heading = 'mb-4 text-xs font-bold text-gray-500'

export default function Home() {
  const hour = new Date().getHours()
  const greeting = hour < 12 ? 'Good morning' : hour < 17 ? 'Good afternoon' : 'Good evening'

  return (
    <div className="mx-auto max-w-6xl space-y-6">
      <header className="flex flex-wrap items-start justify-between gap-3 border-b border-gray-200 pb-5">
        <div>
          <h1 className="text-3xl font-bold">Home</h1>
          <p className="text-gray-500">{greeting} · Your farm at a glance (sample data)</p>
        </div>
        <span className="rounded-xl border border-gray-200 bg-white px-5 py-2 text-sm font-semibold text-brand">
          ● Demo account
        </span>
      </header>

      <div className="flex flex-wrap items-center justify-between gap-4 rounded-2xl bg-brand p-6 text-white">
        <div>
          <h2 className="text-xl font-bold">Field intelligence, in one place.</h2>
          <p>Review crop health, conditions and rover activity.</p>
        </div>
        <Link to="/scan" className="rounded-xl bg-white px-12 py-3 font-semibold text-brand">
          New scan
        </Link>
      </div>

      <section className={card}>
        <h2 className={heading}>FIELD ACTIVITY</h2>
        <div className="grid gap-4 md:grid-cols-3">
          {activity.map(([title, sub]) => (
            <div key={title} className="rounded-xl bg-green-50 p-4">
              <p className="font-semibold text-brand">{title}</p>
              <p className="text-sm text-gray-500">{sub}</p>
            </div>
          ))}
        </div>
      </section>

      <div className="grid gap-6 lg:grid-cols-5">
        <section className={`${card} lg:col-span-3`}>
          <h2 className={heading}>FIELD CONDITIONS</h2>
          <p className="rounded-xl bg-orange-100 p-3 font-semibold text-warn">▲ Elevated fungal risk</p>
          <div className="mt-5 grid grid-cols-3 gap-3">
            {conditions.map(([label, value, note]) => (
              <div key={label} className="rounded-xl border border-gray-200 p-4">
                <p className="text-xs font-bold text-gray-500">{label}</p>
                <p className="text-2xl font-bold">{value}</p>
                <p className="h-5 text-xs text-gray-500">{note}</p>
              </div>
            ))}
          </div>
          <p className="mt-5 text-sm text-gray-500">Warm, humid forecast · monitor susceptible crops.</p>
        </section>

        <section className={`${card} space-y-4 lg:col-span-2`}>
          <h2 className="text-xs font-bold text-gray-500">RECENT CROP FINDINGS</h2>
          {findings.map(([name, status, when]) => (
            <div key={name} className="rounded-xl bg-cream p-4">
              <div className="flex justify-between gap-2">
                <p className="font-semibold">{name}</p>
                <p className="text-sm text-gray-500">{when}</p>
              </div>
              <p className={`text-sm font-semibold ${status === 'Healthy' ? 'text-brand' : 'text-warn'}`}>
                {status}
              </p>
            </div>
          ))}
        </section>
      </div>
    </div>
  )
}