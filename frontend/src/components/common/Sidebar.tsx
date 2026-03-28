import { NavLink } from "react-router-dom";
import {
  Shield,
  LayoutDashboard,
  Scan,
  FileText,
  AlertTriangle,
  BarChart3,
  Key,
  ScrollText,
  Settings,
} from "lucide-react";
import { clsx } from "clsx";

const navItems = [
  { to: "/", icon: LayoutDashboard, label: "Dashboard" },
  { to: "/scan", icon: Scan, label: "Live Scanner" },
  { to: "/policies", icon: FileText, label: "Policies" },
  { to: "/alerts", icon: AlertTriangle, label: "Alerts" },
  { to: "/analytics", icon: BarChart3, label: "Analytics" },
  { to: "/keys", icon: Key, label: "API Keys" },
  { to: "/audit", icon: ScrollText, label: "Audit Log" },
  { to: "/settings", icon: Settings, label: "Settings" },
];

export default function Sidebar() {
  return (
    <aside className="w-64 bg-gray-900 border-r border-gray-800 flex flex-col min-h-screen">
      <div className="p-6 flex items-center gap-3">
        <Shield className="w-8 h-8 text-brand-500" />
        <div>
          <h1 className="text-xl font-bold text-white">GuardNet</h1>
          <p className="text-xs text-gray-500">AI Content Safety</p>
        </div>
      </div>

      <nav className="flex-1 px-3 space-y-1">
        {navItems.map(({ to, icon: Icon, label }) => (
          <NavLink
            key={to}
            to={to}
            end={to === "/"}
            className={({ isActive }) =>
              clsx(
                "flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors",
                isActive
                  ? "bg-brand-600/20 text-brand-400"
                  : "text-gray-400 hover:bg-gray-800 hover:text-gray-200"
              )
            }
          >
            <Icon className="w-5 h-5" />
            {label}
          </NavLink>
        ))}
      </nav>

      <div className="p-4 mx-3 mb-4 rounded-lg bg-gray-800/50 border border-gray-700/50">
        <p className="text-xs text-gray-500">Version 1.0.0</p>
        <p className="text-xs text-gray-600 mt-1">MIT License</p>
      </div>
    </aside>
  );
}
