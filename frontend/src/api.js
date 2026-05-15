const API_BASE = import.meta.env.VITE_API_BASE_URL || "/api/v1";

async function request(path, options = {}) {
  const headers = {
    "Content-Type": "application/json",
    ...options.headers,
  };

  const apiKey = import.meta.env.VITE_API_KEY;
  if (apiKey) {
    headers["X-API-Key"] = apiKey;
  }

  const response = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({}));
    throw new Error(error.message || `Request failed: ${response.status}`);
  }

  if (response.status === 204) return null;
  return response.json();
}

export const api = {
  getStatus: () => request("/automation/status"),
  getDeployments: () => request("/deployments"),
  getInfrastructure: () => request("/infrastructure"),
  provisionStack: (payload) =>
    request("/automation/provision", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  getHealth: () => fetch("/health").then((r) => r.json()),
};
