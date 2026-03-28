import { Routes, Route } from "react-router-dom";
import Sidebar from "./components/common/Sidebar";
import Dashboard from "./components/dashboard/Dashboard";
import LiveScanner from "./components/dashboard/LiveScanner";
import PoliciesPage from "./components/policies/PoliciesPage";
import AlertsPage from "./components/alerts/AlertsPage";
import AnalyticsPage from "./components/analytics/AnalyticsPage";
import KeysPage from "./components/keys/KeysPage";
import AuditPage from "./components/audit/AuditPage";
import SettingsPage from "./components/settings/SettingsPage";

export default function App() {
  return (
    <div className="flex min-h-screen bg-gray-950">
      <Sidebar />
      <main className="flex-1 p-8 overflow-y-auto">
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/scan" element={<LiveScanner />} />
          <Route path="/policies" element={<PoliciesPage />} />
          <Route path="/alerts" element={<AlertsPage />} />
          <Route path="/analytics" element={<AnalyticsPage />} />
          <Route path="/keys" element={<KeysPage />} />
          <Route path="/audit" element={<AuditPage />} />
          <Route path="/settings" element={<SettingsPage />} />
        </Routes>
      </main>
    </div>
  );
}
