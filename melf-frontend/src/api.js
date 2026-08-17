const API_BASE = import.meta.env.VITE_API_BASE || "http://localhost:8000/api";

const TOKEN_KEY = "melf.tokens";

function getTokens() {
  const raw = localStorage.getItem(TOKEN_KEY);
  return raw ? JSON.parse(raw) : null;
}

function setTokens(tokens) {
  localStorage.setItem(TOKEN_KEY, JSON.stringify(tokens));
}

function clearTokens() {
  localStorage.removeItem(TOKEN_KEY);
}

async function refreshAccessToken() {
  const tokens = getTokens();
  if (!tokens?.refresh) throw new Error("No refresh token");
  const res = await fetch(`${API_BASE}/accounts/token/refresh/`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ refresh: tokens.refresh }),
  });
  if (!res.ok) {
    clearTokens();
    throw new Error("Session expired");
  }
  const data = await res.json();
  setTokens({ ...tokens, access: data.access });
  return data.access;
}

/**
 * Core request helper. Attaches the JWT access token, retries once on 401
 * after refreshing, and throws ApiError with the parsed body on failure.
 */
async function request(path, { method = "GET", body, auth = true, retry = true } = {}) {
  const headers = { "Content-Type": "application/json" };
  if (auth) {
    const tokens = getTokens();
    if (tokens?.access) headers.Authorization = `Bearer ${tokens.access}`;
  }

  const res = await fetch(`${API_BASE}${path}`, {
    method,
    headers,
    body: body !== undefined ? JSON.stringify(body) : undefined,
  });

  if (res.status === 401 && auth && retry) {
    try {
      await refreshAccessToken();
      return request(path, { method, body, auth, retry: false });
    } catch {
      clearTokens();
      window.location.assign("/login");
      throw new ApiError("Session expired", 401, null);
    }
  }

  const text = await res.text();
  const data = text ? JSON.parse(text) : null;

  if (!res.ok) {
    throw new ApiError(data?.detail || res.statusText, res.status, data);
  }
  return data;
}

class ApiError extends Error {
  constructor(message, status, data) {
    super(message);
    this.status = status;
    this.data = data;
  }
}

/** DRF's default ModelViewSet.list() paginates ({count, next, previous, results});
 *  custom @action endpoints (me/, at-risk/, stats/, refresh/) return plain arrays/objects.
 *  Call this on anything that hits a plain list() route. */
export function unwrap(data) {
  return data && Array.isArray(data.results) ? data.results : data;
}

export const api = {
  async login(username, password) {
    const data = await request("/accounts/token/", {
      method: "POST",
      body: { username, password },
      auth: false,
    });
    setTokens(data);
    return data;
  },
  register: (data) => request("/accounts/register/", { method: "POST", body: data, auth: false }),
  logout() {
    clearTokens();
  },
  isAuthenticated() {
    return !!getTokens()?.access;
  },
  me: () => request("/accounts/me/"),

  skills: () => request("/content/skills/"),
  modules: () => request("/content/modules/"),
  questions: () => request("/content/questions/"),
  learnerProfileMe: () => request("/learning/profiles/me/"),
  learnerProfiles: () => request("/learning/profiles/"),
  atRiskProfiles: () => request("/learning/profiles/at-risk/"),
  learnerStats: () => request("/learning/profiles/stats/"),

  recommendationsMe: () => request("/recommendations/list/me/"),
  recommendationsForSchool: () => request("/recommendations/list/"),
  refreshRecommendations: () => request("/recommendations/list/me/refresh/", { method: "POST" }),
  updateRecommendation: (id, status) =>
    request(`/recommendations/list/${id}/`, { method: "PATCH", body: { status } }),

  assessmentResults: () => request("/interactions/results/"),
  interactionLogs: () => request("/interactions/logs/"),

  respond: (question_id, submitted_answer, response_latency_ms) =>
    request("/interactions/logs/respond/", {
      method: "POST",
      body: { question_id, submitted_answer, response_latency_ms },
    }),
  logEvent: (event_type, extra = {}) =>
    request("/interactions/logs/event/", {
      method: "POST",
      body: { event_type, timestamp: new Date().toISOString(), ...extra },
    }),

  // --- Content management (teacher/admin) ---
  createModule: (data) => request("/content/modules/", { method: "POST", body: data }),
  updateModule: (id, data) => request(`/content/modules/${id}/`, { method: "PATCH", body: data }),
  deleteModule: (id) => request(`/content/modules/${id}/`, { method: "DELETE" }),

  createQuestion: (data) => request("/content/questions/", { method: "POST", body: data }),
  updateQuestion: (id, data) => request(`/content/questions/${id}/`, { method: "PATCH", body: data }),
  deleteQuestion: (id) => request(`/content/questions/${id}/`, { method: "DELETE" }),

  assessments: () => request("/content/assessments/"),
  assessmentDetail: (id) => request(`/content/assessments/${id}/`),
  createAssessment: (data) => request("/content/assessments/", { method: "POST", body: data }),
  submitAssessmentResult: (assessment, raw_responses) =>
    request("/interactions/results/", { method: "POST", body: { assessment, raw_responses } }),

  // --- Admin: user & school management ---
  adminUsers: () => request("/accounts/users/"),
  adminCreateUser: (data) => request("/accounts/users/", { method: "POST", body: data }),
  updateUser: (id, data) => request(`/accounts/users/${id}/`, { method: "PATCH", body: data }),
  deleteUser: (id) => request(`/accounts/users/${id}/`, { method: "DELETE" }),

  schools: () => request("/accounts/schools/"),
  createSchool: (data) => request("/accounts/schools/", { method: "POST", body: data }),
  updateSchool: (id, data) => request(`/accounts/schools/${id}/`, { method: "PATCH", body: data }),
  deleteSchool: (id) => request(`/accounts/schools/${id}/`, { method: "DELETE" }),
};

export { ApiError };
