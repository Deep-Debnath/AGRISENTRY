import { Link, useLocation } from 'react-router'

export default function Report() {
  const { state } = useLocation()
  if (!state) return <Link to="/scan" className="text-brand underline">Start a new scan</Link>

  const { result, crop, preview, isDefault } = state
  const w = result.weather

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h1 className="text-3xl font-bold">Diagnosis report</h1>
        <Link to="/scan" className="rounded-xl bg-brand px-5 py-3 font-semibold text-white">
          Scan another
        </Link>
      </div>

      <div className="grid items-start gap-6 lg:grid-cols-2">
        <img src={preview} alt="Scanned leaf" className="w-full rounded-2xl" />

        <div className="space-y-4">
          <section className="rounded-2xl bg-white p-5">
            <p className="text-sm capitalize text-gray-500">{crop} · possible diagnosis</p>
            <h2 className="text-2xl font-bold capitalize">{result.disease}</h2>
          </section>

          <section className="rounded-2xl bg-white p-5">
            <h2 className="font-semibold">What to do</h2>
            <p className="mt-1">{result.advice}</p>
          </section>

          <section className="rounded-2xl bg-white p-5">
            <h2 className="font-semibold">Weather conditions</h2>
            {w ? (
              <p className="mt-1 text-sm">
                Out of {w.hours_checked} hours checked, {w.early_blight_favourable_hours} may favour
                early blight and {w.late_blight_favourable_hours} may favour late blight.
              </p>
            ) : <p className="mt-1 text-sm">Weather data unavailable.</p>}
            {isDefault && (
              <p className="mt-1 text-xs text-gray-500">Location unavailable, so Kolkata was used.</p>
            )}
          </section>
        </div>
      </div>
    </div>
  )
}
