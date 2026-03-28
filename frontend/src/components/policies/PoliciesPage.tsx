import { useEffect, useState } from "react";
import { Plus, FileText, Trash2, Edit, Check, X } from "lucide-react";
import { api } from "../../services/api";
import type { Policy } from "../../types";
import StatusBadge from "../common/StatusBadge";

const DEFAULT_YAML = `rules:
  - name: block_injections
    detection_types:
      - prompt_injection
    min_severity: high
    min_confidence: 0.8
    action: block
    enabled: true

  - name: redact_pii
    detection_types:
      - pii
    min_severity: medium
    min_confidence: 0.7
    action: redact
    enabled: true
`;

export default function PoliciesPage() {
  const [policies, setPolicies] = useState<Policy[]>([]);
  const [showCreate, setShowCreate] = useState(false);
  const [name, setName] = useState("");
  const [yaml, setYaml] = useState(DEFAULT_YAML);
  const [action, setAction] = useState("flag");

  useEffect(() => {
    loadPolicies();
  }, []);

  const loadPolicies = () => {
    api.listPolicies().then((d) => setPolicies(d as unknown as Policy[])).catch(console.error);
  };

  const createPolicy = async () => {
    if (!name.trim()) return;
    await api.createPolicy({ name, rules_yaml: yaml, action });
    setShowCreate(false);
    setName("");
    loadPolicies();
  };

  const deletePolicy = async (id: string) => {
    await api.deletePolicy(id);
    loadPolicies();
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold text-white">Policies</h2>
          <p className="text-sm text-gray-400 mt-1">Configure content safety rules with YAML</p>
        </div>
        <button onClick={() => setShowCreate(!showCreate)} className="btn-primary flex items-center gap-2">
          <Plus className="w-4 h-4" />
          New Policy
        </button>
      </div>

      {showCreate && (
        <div className="card space-y-4">
          <h3 className="text-lg font-semibold text-white">Create Policy</h3>
          <div>
            <label className="block text-sm font-medium text-gray-300 mb-1">Name</label>
            <input
              className="input-field w-full"
              placeholder="Policy name"
              value={name}
              onChange={(e) => setName(e.target.value)}
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-300 mb-1">Action</label>
            <select className="input-field w-full" value={action} onChange={(e) => setAction(e.target.value)}>
              <option value="flag">Flag</option>
              <option value="block">Block</option>
              <option value="redact">Redact</option>
              <option value="alert">Alert</option>
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-300 mb-1">Rules (YAML)</label>
            <textarea
              className="input-field w-full h-64 font-mono text-xs"
              value={yaml}
              onChange={(e) => setYaml(e.target.value)}
            />
          </div>
          <div className="flex gap-2">
            <button onClick={createPolicy} className="btn-primary flex items-center gap-1">
              <Check className="w-4 h-4" /> Create
            </button>
            <button onClick={() => setShowCreate(false)} className="btn-secondary flex items-center gap-1">
              <X className="w-4 h-4" /> Cancel
            </button>
          </div>
        </div>
      )}

      <div className="space-y-3">
        {policies.length === 0 ? (
          <div className="card text-center py-12">
            <FileText className="w-12 h-12 text-gray-600 mx-auto mb-3" />
            <p className="text-gray-400">No policies configured yet.</p>
          </div>
        ) : (
          policies.map((policy) => (
            <div key={policy.id} className="card flex items-start justify-between">
              <div className="flex-1">
                <div className="flex items-center gap-2 mb-1">
                  <h3 className="font-semibold text-white">{policy.name}</h3>
                  <span className={`px-2 py-0.5 rounded text-xs ${policy.is_active ? "bg-green-900/30 text-green-400" : "bg-gray-800 text-gray-500"}`}>
                    {policy.is_active ? "Active" : "Inactive"}
                  </span>
                  <span className="px-2 py-0.5 rounded text-xs bg-gray-800 text-gray-400 uppercase">
                    {policy.action}
                  </span>
                </div>
                {policy.description && (
                  <p className="text-sm text-gray-400 mb-2">{policy.description}</p>
                )}
                <div className="flex gap-4 text-xs text-gray-500">
                  <span>Priority: {policy.priority}</span>
                  <span>Injection: {(policy.prompt_injection_threshold * 100).toFixed(0)}%</span>
                  <span>Toxicity: {(policy.toxicity_threshold * 100).toFixed(0)}%</span>
                  <span>PII: {policy.pii_action}</span>
                </div>
              </div>
              <div className="flex gap-1">
                <button className="p-2 hover:bg-gray-800 rounded-lg text-gray-400 hover:text-gray-200">
                  <Edit className="w-4 h-4" />
                </button>
                <button
                  onClick={() => deletePolicy(policy.id)}
                  className="p-2 hover:bg-red-900/30 rounded-lg text-gray-400 hover:text-red-400"
                >
                  <Trash2 className="w-4 h-4" />
                </button>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
