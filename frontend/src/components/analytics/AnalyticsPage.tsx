import { useEffect, useState } from "react";
import { BarChart3, Clock, Target, TrendingDown } from "lucide-react";
import { api } from "../../services/api";
import type { AnalyticsDashboard } from "../../types";
import { formatMs, formatPercent } from "../../utils/format";

export default function AnalyticsPage() {
  const [data, setData] = useState<AnalyticsDashboard | null>(null);

  useEffect(() => {
    api.getDashboard().then((d) => setData(d as unknown as AnalyticsDashboard)).catch(console.error);
  }, []);

  if (!data) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-8 w-8 border-t-2 border-b-2 border-brand-500" />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-white">Analytics</h2>
        <p className="text-sm text-gray-400 mt-1">Detection performance and system metrics</p>
      </div>

      {/* Response Time Card */}
      <div className="card">
        <h3 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
          <Clock className="w-5 h-5 text-blue-400" />
          Response Time Percentiles
        </h3>
        <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-7 gap-4">
          {Object.entries(data.response_time_metrics).map(([key, value]) => (
            <div key={key} className="text-center">
              <p className="text-2xl font-bold text-white">{formatMs(value)}</p>
              <p className="text-xs text-gray-400 mt-1 uppercase">{key.replace("_ms", "")}</p>
            </div>
          ))}
        </div>
      </div>

      {/* Detection Rates */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card">
          <h3 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
            <Target className="w-5 h-5 text-brand-400" />
            Detection Summary
          </h3>
          <div className="space-y-4">
            <div className="flex justify-between items-center p-3 bg-gray-800/50 rounded-lg">
              <span className="text-gray-300">Total Scans</span>
              <span className="text-xl font-bold text-white">{data.total_scans.toLocaleString()}</span>
            </div>
            <div className="flex justify-between items-center p-3 bg-gray-800/50 rounded-lg">
              <span className="text-gray-300">Total Detections</span>
              <span className="text-xl font-bold text-red-400">{data.total_detections.toLocaleString()}</span>
            </div>
            <div className="flex justify-between items-center p-3 bg-gray-800/50 rounded-lg">
              <span className="text-gray-300">Detection Rate</span>
              <span className="text-xl font-bold text-yellow-400">{formatPercent(data.detection_rate)}</span>
            </div>
            <div className="flex justify-between items-center p-3 bg-gray-800/50 rounded-lg">
              <span className="text-gray-300">Average Risk Score</span>
              <span className="text-xl font-bold text-orange-400">{data.avg_risk_score.toFixed(3)}</span>
            </div>
          </div>
        </div>

        <div className="card">
          <h3 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
            <TrendingDown className="w-5 h-5 text-green-400" />
            Quality Metrics
          </h3>
          <div className="space-y-4">
            <div className="flex justify-between items-center p-3 bg-gray-800/50 rounded-lg">
              <span className="text-gray-300">False Positive Rate</span>
              <span className="text-xl font-bold text-green-400">{formatPercent(data.false_positive_rate)}</span>
            </div>
            <div className="flex justify-between items-center p-3 bg-gray-800/50 rounded-lg">
              <span className="text-gray-300">Active Policies</span>
              <span className="text-xl font-bold text-purple-400">{data.active_policies}</span>
            </div>
            <div className="flex justify-between items-center p-3 bg-gray-800/50 rounded-lg">
              <span className="text-gray-300">Open Alerts</span>
              <span className="text-xl font-bold text-orange-400">{data.alerts_open}</span>
            </div>
          </div>
        </div>
      </div>

      {/* Top Categories Table */}
      <div className="card">
        <h3 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
          <BarChart3 className="w-5 h-5 text-yellow-400" />
          Top Threat Categories
        </h3>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-gray-800 text-left">
                <th className="pb-3 text-gray-400 font-medium">Category</th>
                <th className="pb-3 text-gray-400 font-medium text-right">Count</th>
                <th className="pb-3 text-gray-400 font-medium text-right">Percentage</th>
                <th className="pb-3 text-gray-400 font-medium text-right">Avg Confidence</th>
              </tr>
            </thead>
            <tbody>
              {data.top_threat_categories.map((cat) => (
                <tr key={cat.category} className="border-b border-gray-800/50">
                  <td className="py-3 text-gray-200">{cat.category}</td>
                  <td className="py-3 text-gray-300 text-right">{cat.count}</td>
                  <td className="py-3 text-gray-300 text-right">{cat.percentage.toFixed(1)}%</td>
                  <td className="py-3 text-gray-300 text-right">{formatPercent(cat.avg_confidence)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
