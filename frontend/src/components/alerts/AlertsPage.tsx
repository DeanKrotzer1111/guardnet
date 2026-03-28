import { useEffect, useState } from "react";
import { AlertTriangle, CheckCircle, XCircle, ArrowUpCircle } from "lucide-react";
import { api } from "../../services/api";
import type { Alert, AlertStatus } from "../../types";
import StatusBadge from "../common/StatusBadge";
import { formatRelativeTime } from "../../utils/format";

export default function AlertsPage() {
  const [alerts, setAlerts] = useState<Alert[]>([]);
  const [filter, setFilter] = useState<string>("");

  useEffect(() => {
    loadAlerts();
  }, [filter]);

  const loadAlerts = () => {
    const params: Record<string, string> = {};
    if (filter) params.status_filter = filter;
    api.listAlerts(params).then((d) => setAlerts(d as unknown as Alert[])).catch(console.error);
  };

  const updateStatus = async (id: string, status: AlertStatus) => {
    await api.updateAlert(id, { status });
    loadAlerts();
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold text-white">Alerts</h2>
          <p className="text-sm text-gray-400 mt-1">Manage content safety alerts</p>
        </div>
      </div>

      <div className="flex gap-2">
        {["", "open", "acknowledged", "escalated", "resolved", "dismissed"].map((s) => (
          <button
            key={s}
            onClick={() => setFilter(s)}
            className={`px-3 py-1.5 rounded-lg text-sm transition-colors ${
              filter === s
                ? "bg-brand-600/20 text-brand-400 border border-brand-600/50"
                : "bg-gray-800 text-gray-400 border border-gray-700 hover:bg-gray-700"
            }`}
          >
            {s || "All"}
          </button>
        ))}
      </div>

      <div className="space-y-3">
        {alerts.length === 0 ? (
          <div className="card text-center py-12">
            <AlertTriangle className="w-12 h-12 text-gray-600 mx-auto mb-3" />
            <p className="text-gray-400">No alerts found.</p>
          </div>
        ) : (
          alerts.map((alert) => (
            <div key={alert.id} className="card">
              <div className="flex items-start justify-between">
                <div className="flex-1">
                  <div className="flex items-center gap-2 mb-1">
                    <StatusBadge value={alert.severity} />
                    <StatusBadge value={alert.status} type="status" />
                    <span className="text-xs text-gray-500">
                      {formatRelativeTime(alert.created_at)}
                    </span>
                  </div>
                  <h3 className="font-medium text-white mt-1">{alert.title}</h3>
                  {alert.description && (
                    <p className="text-sm text-gray-400 mt-1">{alert.description}</p>
                  )}
                  {alert.source_content && (
                    <p className="text-xs font-mono text-gray-500 mt-2 bg-gray-800 p-2 rounded truncate">
                      {alert.source_content}
                    </p>
                  )}
                </div>
                {alert.status === "open" && (
                  <div className="flex gap-1 ml-4">
                    <button
                      onClick={() => updateStatus(alert.id, "acknowledged")}
                      className="p-1.5 hover:bg-yellow-900/30 rounded text-gray-400 hover:text-yellow-400"
                      title="Acknowledge"
                    >
                      <CheckCircle className="w-4 h-4" />
                    </button>
                    <button
                      onClick={() => updateStatus(alert.id, "escalated")}
                      className="p-1.5 hover:bg-purple-900/30 rounded text-gray-400 hover:text-purple-400"
                      title="Escalate"
                    >
                      <ArrowUpCircle className="w-4 h-4" />
                    </button>
                    <button
                      onClick={() => updateStatus(alert.id, "dismissed")}
                      className="p-1.5 hover:bg-gray-800 rounded text-gray-400 hover:text-gray-200"
                      title="Dismiss"
                    >
                      <XCircle className="w-4 h-4" />
                    </button>
                  </div>
                )}
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
