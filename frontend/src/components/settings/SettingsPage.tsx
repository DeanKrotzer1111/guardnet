import { Shield, Globe, Bell, Database } from "lucide-react";

export default function SettingsPage() {
  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-white">Settings</h2>
        <p className="text-sm text-gray-400 mt-1">Organization and system configuration</p>
      </div>

      {/* Organization */}
      <div className="card space-y-4">
        <h3 className="text-lg font-semibold text-white flex items-center gap-2">
          <Globe className="w-5 h-5 text-brand-400" />
          Organization
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-300 mb-1">Name</label>
            <input className="input-field w-full" defaultValue="My Organization" />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-300 mb-1">Contact Email</label>
            <input className="input-field w-full" defaultValue="admin@example.com" type="email" />
          </div>
        </div>
      </div>

      {/* Detection Thresholds */}
      <div className="card space-y-4">
        <h3 className="text-lg font-semibold text-white flex items-center gap-2">
          <Shield className="w-5 h-5 text-yellow-400" />
          Default Detection Thresholds
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-300 mb-1">
              Prompt Injection Threshold
            </label>
            <input className="input-field w-full" type="number" defaultValue="0.7" step="0.05" min="0" max="1" />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-300 mb-1">
              Toxicity Threshold
            </label>
            <input className="input-field w-full" type="number" defaultValue="0.6" step="0.05" min="0" max="1" />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-300 mb-1">
              Hallucination Threshold
            </label>
            <input className="input-field w-full" type="number" defaultValue="0.5" step="0.05" min="0" max="1" />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-300 mb-1">
              PII Confidence Threshold
            </label>
            <input className="input-field w-full" type="number" defaultValue="0.8" step="0.05" min="0" max="1" />
          </div>
        </div>
      </div>

      {/* Notifications */}
      <div className="card space-y-4">
        <h3 className="text-lg font-semibold text-white flex items-center gap-2">
          <Bell className="w-5 h-5 text-purple-400" />
          Notifications
        </h3>
        <div className="space-y-3">
          {[
            { label: "Critical severity alerts", defaultChecked: true },
            { label: "High severity alerts", defaultChecked: true },
            { label: "Policy violation notifications", defaultChecked: false },
            { label: "Daily summary report", defaultChecked: true },
          ].map((item) => (
            <label key={item.label} className="flex items-center gap-3 text-sm text-gray-300">
              <input
                type="checkbox"
                defaultChecked={item.defaultChecked}
                className="rounded border-gray-700 bg-gray-800 text-brand-500"
              />
              {item.label}
            </label>
          ))}
        </div>
      </div>

      {/* Database */}
      <div className="card space-y-4">
        <h3 className="text-lg font-semibold text-white flex items-center gap-2">
          <Database className="w-5 h-5 text-blue-400" />
          System Info
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-sm">
          <div className="p-3 bg-gray-800/50 rounded-lg">
            <p className="text-gray-400">Version</p>
            <p className="text-white font-mono">1.0.0</p>
          </div>
          <div className="p-3 bg-gray-800/50 rounded-lg">
            <p className="text-gray-400">Detection Engines</p>
            <p className="text-white font-mono">4 active</p>
          </div>
          <div className="p-3 bg-gray-800/50 rounded-lg">
            <p className="text-gray-400">License</p>
            <p className="text-white font-mono">MIT</p>
          </div>
        </div>
      </div>

      <button className="btn-primary">Save Settings</button>
    </div>
  );
}
