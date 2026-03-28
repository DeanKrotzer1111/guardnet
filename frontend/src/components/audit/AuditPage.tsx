import { useEffect, useState } from "react";
import { ScrollText } from "lucide-react";
import { api } from "../../services/api";
import type { AuditLogEntry } from "../../types";
import { formatDate } from "../../utils/format";

interface AuditResponse {
  items: AuditLogEntry[];
  total: number;
  page: number;
  per_page: number;
  pages: number;
}

export default function AuditPage() {
  const [entries, setEntries] = useState<AuditLogEntry[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);

  useEffect(() => {
    api
      .listAuditLogs({ page: String(page), per_page: "25" })
      .then((d) => {
        const data = d as unknown as AuditResponse;
        setEntries(data.items);
        setTotal(data.total);
      })
      .catch(console.error);
  }, [page]);

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-white">Audit Log</h2>
        <p className="text-sm text-gray-400 mt-1">
          Immutable record of all system actions ({total} entries)
        </p>
      </div>

      {entries.length === 0 ? (
        <div className="card text-center py-12">
          <ScrollText className="w-12 h-12 text-gray-600 mx-auto mb-3" />
          <p className="text-gray-400">No audit log entries yet.</p>
        </div>
      ) : (
        <div className="card overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-gray-800 text-left">
                <th className="pb-3 text-gray-400 font-medium">Timestamp</th>
                <th className="pb-3 text-gray-400 font-medium">Actor</th>
                <th className="pb-3 text-gray-400 font-medium">Action</th>
                <th className="pb-3 text-gray-400 font-medium">Resource</th>
                <th className="pb-3 text-gray-400 font-medium">IP Address</th>
              </tr>
            </thead>
            <tbody>
              {entries.map((entry) => (
                <tr key={entry.id} className="border-b border-gray-800/50 hover:bg-gray-800/30">
                  <td className="py-3 text-gray-400 text-xs">{formatDate(entry.created_at)}</td>
                  <td className="py-3 text-gray-300 font-mono text-xs">{entry.actor}</td>
                  <td className="py-3">
                    <span className="px-2 py-0.5 rounded text-xs bg-gray-800 text-gray-300">
                      {entry.action}
                    </span>
                  </td>
                  <td className="py-3 text-gray-400 text-xs">
                    {entry.resource_type}
                    {entry.resource_id && (
                      <span className="text-gray-600 ml-1">#{entry.resource_id.slice(0, 8)}</span>
                    )}
                  </td>
                  <td className="py-3 text-gray-500 font-mono text-xs">{entry.ip_address ?? "-"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
