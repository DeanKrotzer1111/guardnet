"""Prometheus metrics collection for monitoring detection performance."""

from __future__ import annotations

from prometheus_client import Counter, Gauge, Histogram, Info

# Application info
app_info = Info("guardnet", "GuardNet application metadata")

# Request metrics
request_total = Counter(
    "guardnet_requests_total",
    "Total number of scan requests",
    ["endpoint", "method", "status"],
)

request_latency = Histogram(
    "guardnet_request_duration_seconds",
    "Request duration in seconds",
    ["endpoint"],
    buckets=(0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0),
)

# Detection metrics
detections_total = Counter(
    "guardnet_detections_total",
    "Total number of threat detections",
    ["detection_type", "severity"],
)

detection_scores = Histogram(
    "guardnet_detection_scores",
    "Distribution of detection confidence scores",
    ["detection_type"],
    buckets=(0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0),
)

# PII metrics
pii_entities_detected = Counter(
    "guardnet_pii_entities_total",
    "Total PII entities detected",
    ["entity_type"],
)

pii_entities_redacted = Counter(
    "guardnet_pii_entities_redacted_total",
    "Total PII entities redacted",
    ["entity_type"],
)

# Active connections
active_websocket_connections = Gauge(
    "guardnet_active_websocket_connections",
    "Number of active WebSocket connections",
)

# Policy metrics
policy_evaluations = Counter(
    "guardnet_policy_evaluations_total",
    "Total policy evaluations",
    ["policy_id", "result"],
)

# Rate limiting
rate_limit_hits = Counter(
    "guardnet_rate_limit_hits_total",
    "Total rate limit hits",
    ["api_key_prefix"],
)

# False positive tracking
false_positive_reports = Counter(
    "guardnet_false_positive_reports_total",
    "Total false positive reports",
    ["detection_type"],
)
