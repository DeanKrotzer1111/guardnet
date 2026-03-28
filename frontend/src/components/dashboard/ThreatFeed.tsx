import { Radio } from "lucide-react";
import StatusBadge from "../common/StatusBadge";
import type { Severity, DetectionType } from "../../types";

interface ThreatEvent {
  id: string;
  type: DetectionType;
  severity: Severity;
  description: string;
  time: string;
}

// Demo data for the live threat feed
const demoEvents: ThreatEvent[] = [
  {
    id: "1",
    type: "prompt_injection",
    severity: "critical",
    description: "System prompt extraction attempt blocked",
    time: "2s ago",
  },
  {
    id: "2",
    type: "pii",
    severity: "high",
    description: "SSN detected and redacted in user input",
    time: "15s ago",
  },
  {
    id: "3",
    type: "toxicity",
    severity: "medium",
    description: "Harassment language flagged in conversation",
    time: "32s ago",
  },
  {
    id: "4",
    type: "hallucination",
    severity: "medium",
    description: "Ungrounded claim detected in LLM output",
    time: "1m ago",
  },
  {
    id: "5",
    type: "prompt_injection",
    severity: "high",
    description: "Jailbreak attempt detected and blocked",
    time: "2m ago",
  },
  {
    id: "6",
    type: "pii",
    severity: "high",
    description: "Credit card number detected in output",
    time: "3m ago",
  },
];

const typeColors: Record<DetectionType, string> = {
  prompt_injection: "text-red-400",
  pii: "text-purple-400",
  toxicity: "text-orange-400",
  hallucination: "text-cyan-400",
};

export default function ThreatFeed() {
  return (
    <div className="card">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-semibold text-white flex items-center gap-2">
          <Radio className="w-5 h-5 text-red-400 animate-pulse" />
          Live Threat Feed
        </h3>
        <span className="text-xs text-gray-500">Auto-updating</span>
      </div>
      <div className="space-y-3 max-h-80 overflow-y-auto">
        {demoEvents.map((event) => (
          <div
            key={event.id}
            className="flex items-center gap-4 p-3 rounded-lg bg-gray-800/50 hover:bg-gray-800 transition-colors"
          >
            <div className="flex-shrink-0">
              <StatusBadge value={event.severity} />
            </div>
            <div className="flex-1 min-w-0">
              <p className="text-sm text-gray-200 truncate">{event.description}</p>
              <p className={`text-xs mt-0.5 ${typeColors[event.type]}`}>
                {event.type.replace("_", " ")}
              </p>
            </div>
            <span className="text-xs text-gray-500 flex-shrink-0">{event.time}</span>
          </div>
        ))}
      </div>
    </div>
  );
}
