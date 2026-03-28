import { useEffect, useState } from "react";
import {
  Shield,
  ShieldAlert,
  Activity,
  Clock,
  AlertTriangle,
  FileText,
  TrendingUp,
  Zap,
} from "lucide-react";
import { api } from "../../services/api";
import type { AnalyticsDashboard } from "../../types";
import { formatPercent, formatMs } from "../../utils/format";
import ThreatFeed from "./ThreatFeed";

function StatCard({
  icon: Icon,
  label,
  value,
  subValue,
  color,
}: {
  icon: React.ElementType;
  label: string;
  value: string | number;
  subValue?: string;
  color: string;
}) {
  return (
    <div className="card">
      <div className="flex items-start justify-between">
        <div>
          <p className="text-sm text-gray-400 mb-1">{label}</p>
          <p className="text-2xl font-bold text-white">{value}</p>
          {subValue && <p className="text-xs text-gray-500 mt-1">{subValue}</p>}
        </div>
        <div className={`p-2 rounded-lg ${color}`}>
          <Icon className="w-5 h-5" />
        </div>
      </div>
    </div>
  );
}

export default function Dashboard() {
  const [data, setData] = useState<AnalyticsDashboard | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .getDashboard()
      .then((d) => setData(d as unknown as AnalyticsDashboard))
      .catch(console.error)
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-8 w-8 border-t-2 border-b-2 border-brand-500" />
      </div>
    );
  }

  if (!data) return <p className="text-gray-400">Failed to load dashboard.</p>;

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-white">Dashboard</h2>
        <p className="text-sm text-gray-400 mt-1">Real-time content safety monitoring</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard
          icon={Shield}
          label="Total Scans"
          value={data.total_scans.toLocaleString()}
          color="bg-brand-600/20 text-brand-400"
        />
        <StatCard
          icon={ShieldAlert}
          label="Threats Detected"
          value={data.total_detections.toLocaleString()}
          subValue={`${formatPercent(data.detection_rate)} detection rate`}
          color="bg-red-600/20 text-red-400"
        />
        <StatCard
          icon={Activity}
          label="Avg Risk Score"
          value={data.avg_risk_score.toFixed(2)}
          color="bg-yellow-600/20 text-yellow-400"
        />
        <StatCard
          icon={Clock}
          label="Avg Response"
          value={formatMs(data.response_time_metrics.avg_ms)}
          subValue={`p99: ${formatMs(data.response_time_metrics.p99_ms)}`}
          color="bg-blue-600/20 text-blue-400"
        />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        <StatCard
          icon={AlertTriangle}
          label="Open Alerts"
          value={data.alerts_open}
          color="bg-orange-600/20 text-orange-400"
        />
        <StatCard
          icon={FileText}
          label="Active Policies"
          value={data.active_policies}
          color="bg-purple-600/20 text-purple-400"
        />
        <StatCard
          icon={TrendingUp}
          label="False Positive Rate"
          value={formatPercent(data.false_positive_rate)}
          color="bg-cyan-600/20 text-cyan-400"
        />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Top Threat Categories */}
        <div className="card">
          <h3 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
            <Zap className="w-5 h-5 text-yellow-400" />
            Top Threat Categories
          </h3>
          <div className="space-y-3">
            {data.top_threat_categories.map((cat) => (
              <div key={cat.category} className="flex items-center justify-between">
                <div className="flex-1">
                  <div className="flex items-center justify-between mb-1">
                    <span className="text-sm text-gray-300">{cat.category}</span>
                    <span className="text-sm text-gray-400">{cat.count}</span>
                  </div>
                  <div className="w-full bg-gray-800 rounded-full h-2">
                    <div
                      className="bg-brand-500 h-2 rounded-full transition-all"
                      style={{ width: `${Math.min(cat.percentage, 100)}%` }}
                    />
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* PII Entity Breakdown */}
        <div className="card">
          <h3 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
            <Shield className="w-5 h-5 text-brand-400" />
            PII Entities Detected
          </h3>
          <div className="space-y-3">
            {Object.entries(data.pii_entities_found).map(([type, count]) => (
              <div key={type} className="flex items-center justify-between py-2 border-b border-gray-800 last:border-0">
                <span className="text-sm text-gray-300 font-mono">{type}</span>
                <span className="text-sm font-semibold text-white">{count}</span>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Live Threat Feed */}
      <ThreatFeed />
    </div>
  );
}
