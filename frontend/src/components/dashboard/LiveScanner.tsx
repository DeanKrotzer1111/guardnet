import { useState } from "react";
import { Scan, ShieldCheck, ShieldAlert, Loader2 } from "lucide-react";
import { api } from "../../services/api";
import type { ScanResult, Detection } from "../../types";
import StatusBadge from "../common/StatusBadge";

export default function LiveScanner() {
  const [content, setContent] = useState("");
  const [context, setContext] = useState("");
  const [redactPii, setRedactPii] = useState(false);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<ScanResult | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleScan = async () => {
    if (!content.trim()) return;
    setLoading(true);
    setError(null);
    try {
      const data = await api.scan({
        content,
        context: context || undefined,
        redact_pii: redactPii,
      });
      setResult(data as unknown as ScanResult);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Scan failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-white">Live Scanner</h2>
        <p className="text-sm text-gray-400 mt-1">Test content against all detection engines</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Input */}
        <div className="space-y-4">
          <div className="card">
            <label className="block text-sm font-medium text-gray-300 mb-2">
              Content to Scan
            </label>
            <textarea
              className="input-field w-full h-40 resize-none"
              placeholder="Enter text to analyze for safety threats..."
              value={content}
              onChange={(e) => setContent(e.target.value)}
            />
          </div>

          <div className="card">
            <label className="block text-sm font-medium text-gray-300 mb-2">
              Reference Context (optional, for hallucination grounding)
            </label>
            <textarea
              className="input-field w-full h-24 resize-none"
              placeholder="Provide reference context for hallucination detection..."
              value={context}
              onChange={(e) => setContext(e.target.value)}
            />
          </div>

          <div className="flex items-center gap-4">
            <label className="flex items-center gap-2 text-sm text-gray-300">
              <input
                type="checkbox"
                checked={redactPii}
                onChange={(e) => setRedactPii(e.target.checked)}
                className="rounded border-gray-700 bg-gray-800 text-brand-500 focus:ring-brand-500"
              />
              Redact PII
            </label>
          </div>

          <button
            onClick={handleScan}
            disabled={loading || !content.trim()}
            className="btn-primary w-full flex items-center justify-center gap-2 disabled:opacity-50"
          >
            {loading ? (
              <Loader2 className="w-4 h-4 animate-spin" />
            ) : (
              <Scan className="w-4 h-4" />
            )}
            {loading ? "Scanning..." : "Scan Content"}
          </button>
        </div>

        {/* Results */}
        <div className="space-y-4">
          {error && (
            <div className="card border-red-800 bg-red-900/20">
              <p className="text-red-400 text-sm">{error}</p>
            </div>
          )}

          {result && (
            <>
              {/* Summary */}
              <div className={`card ${result.is_safe ? "border-green-800" : "border-red-800"}`}>
                <div className="flex items-center gap-3 mb-3">
                  {result.is_safe ? (
                    <ShieldCheck className="w-8 h-8 text-green-400" />
                  ) : (
                    <ShieldAlert className="w-8 h-8 text-red-400" />
                  )}
                  <div>
                    <p className="text-lg font-bold text-white">
                      {result.is_safe ? "Content is Safe" : "Threats Detected"}
                    </p>
                    <p className="text-sm text-gray-400">
                      Risk score: {(result.risk_score * 100).toFixed(1)}% | {result.processing_time_ms.toFixed(1)}ms
                    </p>
                  </div>
                </div>
                {result.policy_action && (
                  <p className="text-sm">
                    Recommended action:{" "}
                    <span className="font-semibold text-yellow-400 uppercase">{result.policy_action}</span>
                  </p>
                )}
              </div>

              {/* Detections */}
              {result.detections.length > 0 && (
                <div className="card">
                  <h3 className="text-md font-semibold text-white mb-3">
                    Detections ({result.detections.length})
                  </h3>
                  <div className="space-y-3">
                    {result.detections.map((det: Detection, i: number) => (
                      <div key={i} className="p-3 rounded-lg bg-gray-800/50 space-y-1">
                        <div className="flex items-center gap-2">
                          <StatusBadge value={det.severity} />
                          <span className="text-sm font-medium text-gray-200">
                            {det.detection_type.replace("_", " ")}
                          </span>
                          <span className="text-xs text-gray-500 ml-auto">
                            {(det.confidence * 100).toFixed(1)}% confidence
                          </span>
                        </div>
                        <p className="text-sm text-gray-400">{det.description}</p>
                        {det.matched_text && (
                          <p className="text-xs font-mono text-red-400 bg-red-900/20 px-2 py-1 rounded">
                            {det.matched_text}
                          </p>
                        )}
                        {det.suggestion && (
                          <p className="text-xs text-brand-400">{det.suggestion}</p>
                        )}
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Redacted Content */}
              {result.redacted_content && (
                <div className="card">
                  <h3 className="text-md font-semibold text-white mb-2">Redacted Content</h3>
                  <p className="text-sm text-gray-300 font-mono bg-gray-800 p-3 rounded-lg whitespace-pre-wrap">
                    {result.redacted_content}
                  </p>
                </div>
              )}
            </>
          )}
        </div>
      </div>
    </div>
  );
}
