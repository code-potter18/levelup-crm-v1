const API_URL = '/api';

const apiFetch = async (endpoint, options = {}) => {
    const token = localStorage.getItem('token');
    const headers = {
        ...options.headers,
    };

    if (token) {
        headers['Authorization'] = `Bearer ${token}`;
    }

    if (options.body && !(options.body instanceof FormData)) {
        headers['Content-Type'] = 'application/json';
        options.body = JSON.stringify(options.body);
    }

    const response = await fetch(`${API_URL}${endpoint}`, {
        ...options,
        headers
    });

    if (response.status === 401) {
        localStorage.clear();
        window.location.href = '/login';
        return;
    }

    return response.json();
};

const AuthService = {
    login: (data) => apiFetch('/login', { method: 'POST', body: data }),
    signup: (data) => apiFetch('/signup', { method: 'POST', body: data }),
    logout: () => {
        localStorage.clear();
        window.location.href = '/login';
    }
};
