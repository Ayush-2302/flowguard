const API = import.meta.env.VITE_API_URL || 'http://localhost:8000';
const TOKEN = import.meta.env.VITE_FLOWGUARD_TOKEN || 'local-demo-token-change-me';
const headers = { Authorization: `Bearer ${TOKEN}`, 'Content-Type': 'application/json' };
export async function api(path, options = {}) {
  const response = await fetch(`${API}${path}`, { ...options, headers: { ...headers, ...options.headers } });
  if (!response.ok) throw new Error((await response.json().catch(() => ({}))).detail || `FlowGuard API error (${response.status})`);
  return response.json();
}
