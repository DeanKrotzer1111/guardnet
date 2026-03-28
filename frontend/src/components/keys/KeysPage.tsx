import { useEffect, useState } from "react";
import { Key, Plus, Trash2, Copy, Check } from "lucide-react";
import { api } from "../../services/api";
import type { ApiKey } from "../../types";
import { formatRelativeTime } from "../../utils/format";

export default function KeysPage() {
  const [keys, setKeys] = useState<ApiKey[]>([]);
  const [showCreate, setShowCreate] = useState(false);
  const [name, setName] = useState("");
  const [rateLimit, setRateLimit] = useState(100);
  const [newKey, setNewKey] = useState<string | null>(null);
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    loadKeys();
  }, []);

  const loadKeys = () => {
    api.listKeys().then((d) => setKeys(d as unknown as ApiKey[])).catch(console.error);
  };

  const createKey = async () => {
    if (!name.trim()) return;
    const result = await api.createKey({ name, rate_limit: rateLimit });
    setNewKey((result as Record<string, string>).key);
    setShowCreate(false);
    setName("");
    loadKeys();
  };

  const revokeKey = async (id: string) => {
    await api.revokeKey(id);
    loadKeys();
  };

  const copyKey = () => {
    if (newKey) {
      navigator.clipboard.writeText(newKey);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold text-white">API Keys</h2>
          <p className="text-sm text-gray-400 mt-1">Manage authentication keys</p>
        </div>
        <button onClick={() => setShowCreate(!showCreate)} className="btn-primary flex items-center gap-2">
          <Plus className="w-4 h-4" />
          Generate Key
        </button>
      </div>

      {newKey && (
        <div className="card border-brand-700 bg-brand-900/10">
          <p className="text-sm text-brand-400 font-medium mb-2">
            New API key created! Copy it now - it will not be shown again.
          </p>
          <div className="flex items-center gap-2">
            <code className="flex-1 bg-gray-800 text-brand-300 px-3 py-2 rounded font-mono text-sm">
              {newKey}
            </code>
            <button onClick={copyKey} className="btn-secondary flex items-center gap-1">
              {copied ? <Check className="w-4 h-4" /> : <Copy className="w-4 h-4" />}
              {copied ? "Copied" : "Copy"}
            </button>
          </div>
          <button onClick={() => setNewKey(null)} className="text-xs text-gray-500 mt-2 hover:text-gray-400">
            Dismiss
          </button>
        </div>
      )}

      {showCreate && (
        <div className="card space-y-4">
          <h3 className="text-lg font-semibold text-white">Generate New Key</h3>
          <div>
            <label className="block text-sm font-medium text-gray-300 mb-1">Name</label>
            <input className="input-field w-full" placeholder="Production API Key" value={name} onChange={(e) => setName(e.target.value)} />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-300 mb-1">Rate Limit (req/min)</label>
            <input type="number" className="input-field w-32" value={rateLimit} onChange={(e) => setRateLimit(Number(e.target.value))} min={1} max={10000} />
          </div>
          <button onClick={createKey} className="btn-primary">Generate</button>
        </div>
      )}

      <div className="space-y-3">
        {keys.length === 0 ? (
          <div className="card text-center py-12">
            <Key className="w-12 h-12 text-gray-600 mx-auto mb-3" />
            <p className="text-gray-400">No API keys yet.</p>
          </div>
        ) : (
          keys.map((key) => (
            <div key={key.id} className="card flex items-center justify-between">
              <div>
                <div className="flex items-center gap-2 mb-1">
                  <h3 className="font-medium text-white">{key.name}</h3>
                  <span className={`px-2 py-0.5 rounded text-xs ${key.is_active ? "bg-green-900/30 text-green-400" : "bg-red-900/30 text-red-400"}`}>
                    {key.is_active ? "Active" : "Revoked"}
                  </span>
                </div>
                <div className="flex gap-4 text-xs text-gray-500">
                  <span className="font-mono">{key.key_prefix}...</span>
                  <span>{key.rate_limit} req/min</span>
                  {key.last_used_at && <span>Last used: {formatRelativeTime(key.last_used_at)}</span>}
                </div>
              </div>
              {key.is_active && (
                <button
                  onClick={() => revokeKey(key.id)}
                  className="p-2 hover:bg-red-900/30 rounded-lg text-gray-400 hover:text-red-400"
                  title="Revoke"
                >
                  <Trash2 className="w-4 h-4" />
                </button>
              )}
            </div>
          ))
        )}
      </div>
    </div>
  );
}
