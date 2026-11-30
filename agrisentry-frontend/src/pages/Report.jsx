
import { Link, useLocation } from 'react-router'

export default function Report() {
  const { state } = useLocation()

  if (!state) {
    return (
      <Link to="/scan" className="text-brand underline">
        Start a new scan
      </Link>
    )
  }

  const { result, crop, preview, location, scanId } = state
  const diagnosis = result.diagnosis || result.answer || 'No diagnosis returned.'
  const weather = result.weather

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-3xl font-bold">Diagnosis report</h1>
          <p className="text-sm text-gray-500">
            {crop} · {location} · Scan ID: {scanId}
          </p>
        </div>

        <Link to="/scan" className="rounded-xl bg-brand px-5 py-3 font-semibold text-white">
          Scan another
        </Link>
      </div>

      <div className="grid items-start gap-6 lg:grid-cols-2">
        {preview && (
          <img
            src={preview}
            alt="Scanned crop"
            className="w-full rounded-2xl"
          />
        )}

        <div className="space-y-4">
          <section className="rounded-2xl bg-white p-5">
            <p className="text-sm capitalize text-gray-500">
              {crop} · AI agricultural assessment
            </p>
            <div className="mt-3 whitespace-pre-wrap leading-7">
              {diagnosis}
            </div>
          </section>

          <section className="rounded-2xl bg-white p-5">
            <h2 className="font-semibold">Weather conditions</h2>

            {weather ? (
              <div className="mt-2 space-y-2 text-sm">
                <p>Hours checked: {weather.hours_checked}</p>
                <p>
                  Early blight favourable hours: {weather.early_blight_favourable_hours}
                </p>
                <p>
                  Late blight favourable hours: {weather.late_blight_favourable_hours}
                </p>
                <p className="text-gray-500">
                  These values indicate favourable environmental conditions,
                  not confirmed disease infection.
                </p>
              </div>
            ) : (
              <p className="mt-1 text-sm">Weather data unavailable.</p>
            )}
          </section>
        </div>
      </div>
    </div>
  )
}
