import { defineStore } from 'pinia';

export const useAuthStore = defineStore('auth', {
  state: () => ({
    token: sessionStorage.getItem('token') || null,
  }),
  getters: {
    isAuthenticated: state => !!state.token,
  },
  actions: {
    
    async login(username, password) {
      const res = await fetch('http://localhost:8000/api/v1/token/login/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, password }),
      });
      const data = await res.json();
      if (!res.ok) {
        throw new Error(data.detail || 'Error: Invalid username or password');
      }
      this.token = data.auth_token;
      sessionStorage.setItem('token', data.auth_token);
    },

    async logout() {
      if (this.token) {
        await fetch('http://localhost:8000/api/v1/token/logout/', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            Authorization: `Token ${this.token}`,
          },
        });
      }
      this.clearToken();
    },

    setToken(token) {
      this.token = token;
      sessionStorage.setItem('token', token);
    },
    clearToken() {
      this.token = null;
      sessionStorage.removeItem('token');
    },
  },
});
