const BASE_URL = "/api";

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${BASE_URL}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...options?.headers,
    },
    ...options,
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: response.statusText }));
    throw new Error(error.detail || `Request failed: ${response.status}`);
  }

  if (response.status === 204) return undefined as T;
  return response.json();
}

export const api = {
  // Scan
  scan: (body: Record<string, unknown>) => request<Record<string, unknown>>("/scan", { method: "POST", body: JSON.stringify(body) }),

  // Policies
  listPolicies: () => request<Record<string, unknown>[]>("/policies"),
  createPolicy: (body: Record<string, unknown>) => request<Record<string, unknown>>("/policies", { method: "POST", body: JSON.stringify(body) }),
  updatePolicy: (id: string, body: Record<string, unknown>) => request<Record<string, unknown>>(`/policies/${id}`, { method: "PUT", body: JSON.stringify(body) }),
  deletePolicy: (id: string) => request<void>(`/policies/${id}`, { method: "DELETE" }),

  // Alerts
  listAlerts: (params?: Record<string, string>) => {
    const query = params ? "?" + new URLSearchParams(params).toString() : "";
    return request<Record<string, unknown>[]>(`/alerts${query}`);
  },
  updateAlert: (id: string, body: Record<string, unknown>) => request<Record<string, unknown>>(`/alerts/${id}`, { method: "PATCH", body: JSON.stringify(body) }),
  getAlertStats: () => request<Record<string, unknown>>("/alerts/stats"),

  // API Keys
  listKeys: () => request<Record<string, unknown>[]>("/keys"),
  createKey: (body: Record<string, unknown>) => request<Record<string, unknown>>("/keys", { method: "POST", body: JSON.stringify(body) }),
  revokeKey: (id: string) => request<void>(`/keys/${id}`, { method: "DELETE" }),

  // Analytics
  getDashboard: () => request<Record<string, unknown>>("/analytics/dashboard"),

  // Audit
  listAuditLogs: (params?: Record<string, string>) => {
    const query = params ? "?" + new URLSearchParams(params).toString() : "";
    return request<Record<string, unknown>>(`/audit${query}`);
  },
};
