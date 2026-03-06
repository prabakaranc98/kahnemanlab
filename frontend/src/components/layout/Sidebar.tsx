import { NavLink } from 'react-router-dom'
import { FlaskConical, BarChart3, Brain, Activity } from 'lucide-react'
import { cn } from '../../lib/utils'

const nav = [
  { to: '/experiments', label: 'Experiments', icon: FlaskConical },
  { to: '/runs', label: 'Runs', icon: Activity },
  { to: '/signals', label: 'Signals', icon: Brain },
  { to: '/analysis', label: 'Analysis', icon: BarChart3 },
]

export default function Sidebar() {
  return (
    <aside className="w-48 flex-shrink-0 border-r border-klab-border bg-klab-surface flex flex-col">
      {/* Logo */}
      <div className="px-4 py-4 border-b border-klab-border">
        <div className="text-xs font-semibold text-klab-subtle uppercase tracking-widest">Kahneman</div>
        <div className="text-sm font-semibold text-klab-text">Lab</div>
      </div>

      {/* Nav */}
      <nav className="flex-1 py-4 space-y-0.5 px-2">
        {nav.map(({ to, label, icon: Icon }) => (
          <NavLink
            key={to}
            to={to}
            className={({ isActive }) =>
              cn(
                'flex items-center gap-2.5 px-2 py-2 text-xs transition-colors',
                isActive
                  ? 'text-klab-text bg-klab-muted'
                  : 'text-klab-subtle hover:text-klab-text hover:bg-klab-muted/50'
              )
            }
          >
            <Icon size={14} />
            {label}
          </NavLink>
        ))}
      </nav>

      {/* Version */}
      <div className="px-4 py-3 border-t border-klab-border text-xs text-klab-subtle">
        v0.1.0
      </div>
    </aside>
  )
}
