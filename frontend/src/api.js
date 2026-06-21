const API_BASE = 'http://localhost:8080/api/v1';

async function request(endpoint, options = {}) {
  const url = `${API_BASE}${endpoint}`;
  const config = {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  };

  const response = await fetch(url, config);
  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.message || data.detail || 'Request failed');
  }

  return data;
}

// ─── Ticket APIs ────────────────────────────────────────────────────────────

export const ticketApi = {
  list: (params = {}) => {
    const query = new URLSearchParams();
    if (params.status) query.set('status', params.status);
    if (params.priority) query.set('priority', params.priority);
    if (params.category) query.set('category', params.category);
    if (params.page) query.set('page', params.page);
    if (params.page_size) query.set('page_size', params.page_size);
    return request(`/tickets?${query.toString()}`);
  },

  get: (id) => request(`/tickets/${id}`),

  create: (data) => request('/tickets', {
    method: 'POST',
    body: JSON.stringify(data),
  }),

  updateStatus: (id, data) => request(`/tickets/${id}/status`, {
    method: 'PATCH',
    body: JSON.stringify(data),
  }),

  assign: (id, data) => request(`/tickets/${id}/assign`, {
    method: 'PATCH',
    body: JSON.stringify(data),
  }),

  stats: () => request('/tickets/stats'),
};

// ─── Agent APIs ─────────────────────────────────────────────────────────────

export const agentApi = {
  list: () => request('/agents'),

  get: (id) => request(`/agents/${id}`),

  create: (data) => request('/agents', {
    method: 'POST',
    body: JSON.stringify(data),
  }),

  update: (id, data) => request(`/agents/${id}`, {
    method: 'PATCH',
    body: JSON.stringify(data),
  }),

  delete: (id) => request(`/agents/${id}`, {
    method: 'DELETE',
  }),
};
