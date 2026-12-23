// Use the same Flask origin for API and frontend requests.
const API_BASE = window.location.origin;
// The Flask /api.js route injects the backend environment value.
const API_KEY = window.CIVIC_SENTINEL_API_KEY || "civic-sentinel-local-key";

function apiFetch(path, options = {}) {
	const headers = new Headers(options.headers || {});
	headers.set("X-API-Key", API_KEY);
	return fetch(`${API_BASE}${path}`, { ...options, headers });
}
