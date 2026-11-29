import { NavLink, Outlet } from 'react-router'

const tabs = [
  { to: '/', label: 'Home' },
  { to: '/control', label: 'Rover Control' },
  { to: '/scan', label: 'Scan' },
  { to: '/monitor', label: 'Monitor' },
  { to: '/analytics', label: 'Analytics' },
  { to: '/ask', label: 'Ask' },
]

export default function Layout() {
  return (
    <div className="min-h-screen md:flex">
      <nav className="fixed inset-x-0 bottom-0 z-10 flex border-t border-gray-200 bg-white md:sticky md:top-0 md:h-screen md:w-60 md:shrink-0 md:flex-col md:gap-2 md:border-r md:border-t-0 md:p-4">
        <div className="hidden px-4 pb-6 pt-2 md:block">
          <p className="text-2xl font-bold text-brand">❖ AgriSentry</p>
          <p className="mt-1 text-xs font-semibold text-gray-500">SMART AGRICULTURE</p>
        </div>

        {tabs.map((tab) => (
          <NavLink
            key={tab.to}
            to={tab.to}
            end
            className={({ isActive }) =>
              `flex flex-1 items-center justify-center gap-4 py-4 text-sm md:flex-none md:justify-start md:rounded-xl md:px-4 md:py-3 md:text-base ${
                isActive ? 'font-bold text-brand md:bg-green-50' : 'text-gray-500 md:hover:bg-gray-50'
              }`
            }
          >
            <span className="hidden h-2.5 w-2.5 bg-current md:block" aria-hidden="true" />
            {tab.label}
          </NavLink>
        ))}

        <div className="mt-auto hidden px-4 text-sm text-gray-500 md:block">
          <p>● Rover: disconnected</p>
          <p className="mt-2 text-xs">Prototype interface</p>
        </div>
      </nav>

      <main className="min-w-0 flex-1 p-4 pb-24 md:p-8">
        <div className="mx-auto max-w-6xl">
          <Outlet />
        </div>
      </main>
    </div>
  )
}