// Use the same Flask origin for API and frontend requests.
const API_BASE = window.location.origin;
// Keep this value in sync with CIVIC_SENTINEL_API_KEY used by the backend.
const API_KEY = "civic-sentinel-local-key";

function apiFetch(path, options = {}) {
	const headers = new Headers(options.headers || {});
	headers.set("X-API-Key", API_KEY);
	return fetch(`${API_BASE}${path}`, { ...options, headers });
}
