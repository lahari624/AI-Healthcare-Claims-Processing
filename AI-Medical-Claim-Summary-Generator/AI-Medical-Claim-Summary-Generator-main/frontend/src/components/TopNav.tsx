import { NavLink } from "react-router-dom";
import { FileScan, Search, Upload } from "lucide-react";
import clsx from "clsx";

const NAV_ITEMS = [
  { to: "/", label: "Analyze", icon: Upload, end: true },
  { to: "/claims", label: "My Claims", icon: Search, end: false },
];

export function TopNav() {
  return (
    <header className="border-b border-line bg-white sticky top-0 z-10">
      <div className="max-w-6xl mx-auto px-6 h-16 flex items-center justify-between">
        <div className="flex items-center gap-2.5">
          <div className="h-8 w-8 rounded-lg bg-jade flex items-center justify-center">
            <FileScan className="h-4.5 w-4.5 text-white" strokeWidth={2.5} />
          </div>
          <div>
            <span className="font-display font-semibold text-lg text-ink tracking-tight">ClaimScan AI</span>
            <span className="hidden sm:inline text-xs text-ink-faint ml-2">Free &middot; No sign-up</span>
          </div>
        </div>
        <nav className="flex items-center gap-1">
          {NAV_ITEMS.map(({ to, label, icon: Icon, end }) => (
            <NavLink
              key={to}
              to={to}
              end={end}
              className={({ isActive }) =>
                clsx(
                  "flex items-center gap-1.5 rounded-sm px-3 py-2 text-sm font-medium transition-colors",
                  isActive ? "bg-jade-tint text-jade-dark" : "text-ink-soft hover:bg-paper hover:text-ink"
                )
              }
            >
              <Icon className="h-4 w-4" />
              <span className="hidden sm:inline">{label}</span>
            </NavLink>
          ))}
        </nav>
      </div>
    </header>
  );
}
