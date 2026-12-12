export const BASE_URL = (import.meta.env.VITE_API_URL || 'http://localhost:8000').replace(/\/$/, '');
const TOKEN_KEY = 'elfii_token';

export const tokenStore = {
    get: () => localStorage.getItem(TOKEN_KEY),
    set: (t) => localStorage.setItem(TOKEN_KEY, t),
    clear: () => localStorage.removeItem(TOKEN_KEY),
};

let onUnauthorized = null;
export const setUnauthorizedHandler = (fn) => {
    onUnauthorized = fn;
};

export class ApiError extends Error {
    constructor(message, status) {
        super(message);
        this.status = status;
    }
}

function extractMessage(data, status) {
    const detail = data?.detail;
    if (typeof detail === 'string') return detail;
    if (Array.isArray(detail)) {
        return detail
            .map((e) => {
                const field = Array.isArray(e.loc) ? e.loc[e.loc.length - 1] : null;
                return field ? `${field}: ${e.msg}` : e.msg;
            })
            .join('; ');
    }
    return `Eroare neașteptată (${status})`;
}

async function request(path, {method = 'GET', body, auth = true} = {}) {
    const headers = {};
    const isFormData = body instanceof FormData;
    if (body !== undefined && !isFormData) {
        headers['Content-Type'] = 'application/json';
    }
    const token = tokenStore.get();
    if (auth && token) headers.Authorization = `Bearer ${token}`;

    let res;
    try {
        res = await fetch(`${BASE_URL}${path}`, {
            method,
            headers,
            body: body === undefined ? undefined : isFormData ? body : JSON.stringify(body),
        });
    } catch {
        throw new ApiError('Nu mă pot conecta la server. Verifică dacă backend-ul rulează.', 0);
    }

    const data = await res.json().catch(() => null);
    if (!res.ok) {
        if (res.status === 401 && auth && token && onUnauthorized) onUnauthorized();
        throw new ApiError(extractMessage(data, res.status), res.status);
    }
    return data;
}

export const api = {
    // --- Auth & profil
    register: (payload) => request('/auth/register', {method: 'POST', body: payload, auth: false}),
    login: (username, parola) =>
        request('/auth/login', {method: 'POST', body: {username, parola}, auth: false}),
    me: () => request('/auth/me'),
    changePassword: (old_password, new_password) =>
        request('/auth/password', {method: 'PATCH', body: {old_password, new_password}}),

    // --- Scrisori (publice + elf)
    listLetters: (page, limit = 9) => request(`/letters?page=${page}&limit=${limit}`, {auth: false}),
    getLetter: (id) => request(`/letters/${id}`, {auth: false}),
    myLetters: () => request('/letters/my'),
    claimLetter: (id) => request(`/letters/${id}/claim`, {method: 'POST'}),
    cancelLetter: (id) => request(`/letters/${id}/cancel`, {method: 'POST'}),

    // --- Evenimente
    // period: 'present' (în desfășurare + viitoare) | 'past' (trecute) | 'all'
    // Răspuns: { items: [...], total }
    listEvents: ({period = 'all', limit, offset = 0} = {}) => {
        const params = new URLSearchParams({period});
        if (limit) params.set('limit', String(limit));
        if (offset) params.set('offset', String(offset));
        return request(`/events?${params}`, {auth: false});
    },
    getEvent: (id) => request(`/events/${id}`, {auth: false}),
    createEvent: (data) => request('/events', {method: 'POST', body: data}),
    updateEvent: (id, data) => request(`/events/${id}`, {method: 'PUT', body: data}),
    deleteEvent: (id) => request(`/events/${id}`, {method: 'DELETE'}),

    // --- Necesități & Obiecte donate
    listNeeds: () => request('/needs', {auth: false}),
    createNeed: (data) => request('/needs', {method: 'POST', body: data}),
    updateNeed: (id, data) => request(`/needs/${id}`, {method: 'PUT', body: data}),
    deleteNeed: (id) => request(`/needs/${id}`, {method: 'DELETE'}),
    donateNeed: (id, cantitate = 1) =>
        request(`/needs/${id}/donate`, {method: 'POST', body: {cantitate}}),

    // --- Admin & Moderator
    adminLetters: () => request('/admin/letters'),
    uploadLetterOcr: (file) => {
        const formData = new FormData();
        formData.append('file', file);
        return request('/admin/letters/ocr', {method: 'POST', body: formData});
    },
    createLetter: (data) => request('/admin/letters', {method: 'POST', body: data}),
    updateLetter: (id, data) => request(`/admin/letters/${id}`, {method: 'PUT', body: data}),
    deleteLetter: (id) => request(`/admin/letters/${id}`, {method: 'DELETE'}),
    searchUsers: (username) => request(`/admin/users/search?username=${encodeURIComponent(username)}`),
    setUserRole: (userId, role) => request(`/admin/users/${userId}/role`, {method: 'PATCH', body: {role}}),

    // --- Recepționer
    receptionOrders: () => request('/receptioner/orders'),
    receptionAction: (id, action) =>
        request(`/receptioner/orders/${id}`, {method: 'PATCH', body: {action}}),
};