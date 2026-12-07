const API_BASE = import.meta.env.VITE_API_URL || "http://localhost:8000";

export function getToken() {
  return localStorage.getItem("skillora_token");
}

export function setToken(token) {
  if (token) {
    localStorage.setItem("skillora_token", token);
  } else {
    localStorage.removeItem("skillora_token");
  }
}

async function request(path, options = {}) {
  const token = getToken();
  const headers = {
    "Content-Type": "application/json",
    ...(options.headers || {}),
  };
  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }

  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
  });

  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    const message =
      typeof data.detail === "string"
        ? data.detail
        : Array.isArray(data.detail)
        ? data.detail.map((e) => e.msg).join(", ")
        : "Request failed";
    const err = new Error(message);
    err.status = res.status;
    throw err;
  }
  return data;
}

export const api = {
  // Public
  publicStats: () => request("/api/public-stats"),
  // Auth
  register: (body) => request("/api/auth/register", { method: "POST", body: JSON.stringify(body) }),
  login: (body) => request("/api/auth/login", { method: "POST", body: JSON.stringify(body) }),
  demoLogin: () => request("/api/auth/demo-login", { method: "POST" }),
  me: () => request("/api/auth/me"),
  // Dashboard
  dashboard: () => request("/api/dashboard"),
  // Students / BuilderHub
  listStudents: () => request("/api/students"),
  searchStudents: (params) => {
    const qs = new URLSearchParams();
    Object.entries(params).forEach(([k, v]) => {
      if (v !== undefined && v !== null && String(v).trim() !== "") qs.set(k, v);
    });
    return request(`/api/students/search?${qs.toString()}`);
  },
  getStudent: (id) => request(`/api/students/${id}`),
  updateMe: (body) => request("/api/students/me", { method: "PUT", body: JSON.stringify(body) }),
  // Projects
  createProject: (body) => request("/api/projects", { method: "POST", body: JSON.stringify(body) }),
  listProjects: (mineOnly = false) => request(`/api/projects?mine_only=${mineOnly}`),
  getProject: (id) => request(`/api/projects/${id}`),
  // AI Engine
  analyzeProject: (body) => request("/api/ai/analyze-project", { method: "POST", body: JSON.stringify(body) }),
  skillGap: (body) => request("/api/ai/skill-gap", { method: "POST", body: JSON.stringify(body) }),
  recommendations: (body) => request("/api/ai/recommendations", { method: "POST", body: JSON.stringify(body) }),
  // Invitations
  sendInvitation: (body) => request("/api/invitations", { method: "POST", body: JSON.stringify(body) }),
  receivedInvitations: () => request("/api/invitations/received"),
  sentInvitations: () => request("/api/invitations/sent"),
  acceptInvitation: (id) => request(`/api/invitations/${id}/accept`, { method: "PUT" }),
  rejectInvitation: (id) => request(`/api/invitations/${id}/reject`, { method: "PUT" }),
  cancelInvitation: (id) => request(`/api/invitations/${id}`, { method: "DELETE" }),
  // Workspace Tasks
  listTasks: (projectId) => request(`/api/projects/${projectId}/tasks`),
  createTask: (projectId, body) =>
    request(`/api/projects/${projectId}/tasks`, { method: "POST", body: JSON.stringify(body) }),
  updateTask: (taskId, body) =>
    request(`/api/tasks/${taskId}`, { method: "PUT", body: JSON.stringify(body) }),
};
