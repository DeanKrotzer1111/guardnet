export type Severity = "low" | "medium" | "high" | "critical";
export type DetectionType = "prompt_injection" | "pii" | "toxicity" | "hallucination";
export type AlertStatus = "open" | "acknowledged" | "dismissed" | "escalated" | "resolved";

export interface Detection {
  detected: boolean;
  detection_type: DetectionType;
  confidence: number;
  severity: Severity;
  category: string;
  description: string;
  matched_text: string | null;
  start_position: number | null;
  end_position: number | null;
  suggestion: string | null;
  metadata: Record<string, unknown>;
}

export interface ScanResult {
  scan_id: string;
  timestamp: string;
  is_safe: boolean;
  risk_score: number;
  detections: Detection[];
  detection_summary: Record<string, number>;
  redacted_content: string | null;
  redactions: Array<Record<string, unknown>> | null;
  processing_time_ms: number;
  policy_action: string | null;
}

export interface Alert {
  id: string;
  organization_id: string;
  detection_type: DetectionType;
  severity: Severity;
  status: AlertStatus;
  confidence_score: number;
  title: string;
  description: string | null;
  source_content: string | null;
  created_at: string;
}

export interface Policy {
  id: string;
  organization_id: string;
  name: string;
  description: string | null;
  rules_yaml: string;
  is_active: boolean;
  priority: number;
  action: string;
  prompt_injection_threshold: number;
  toxicity_threshold: number;
  pii_action: string;
  created_at: string;
  updated_at: string;
}

export interface ApiKey {
  id: string;
  name: string;
  key_prefix: string;
  scopes: string[] | null;
  rate_limit: number;
  is_active: boolean;
  last_used_at: string | null;
  expires_at: string | null;
  created_at: string;
}

export interface AnalyticsDashboard {
  total_scans: number;
  total_detections: number;
  detection_rate: number;
  avg_risk_score: number;
  top_threat_categories: ThreatCategory[];
  response_time_metrics: ResponseTimeMetrics;
  pii_entities_found: Record<string, number>;
  false_positive_rate: number;
  active_policies: number;
  alerts_open: number;
}

export interface ThreatCategory {
  category: string;
  count: number;
  percentage: number;
  avg_confidence: number;
  severity_distribution: Record<string, number>;
}

export interface ResponseTimeMetrics {
  p50_ms: number;
  p90_ms: number;
  p95_ms: number;
  p99_ms: number;
  avg_ms: number;
  min_ms: number;
  max_ms: number;
}

export interface AuditLogEntry {
  id: string;
  organization_id: string | null;
  actor: string;
  action: string;
  resource_type: string;
  resource_id: string | null;
  details: Record<string, unknown> | null;
  ip_address: string | null;
  created_at: string;
}
