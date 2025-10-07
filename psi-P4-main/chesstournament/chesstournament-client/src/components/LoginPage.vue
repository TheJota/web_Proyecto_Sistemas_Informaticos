<template>
  <div class="login-page">
    <div class="login-card">
      <h2>⚙️ Login</h2>
      <input
        v-model="username"
        placeholder="Username"
        autocomplete="username"
        data-cy="username" 
      />
      <input
        v-model="password"
        type="password"
        placeholder="Password"
        autocomplete="current-password"
        data-cy="password" 
      />
      <button @click="login" data-cy="login-button" >Log In</button>
      <div v-if="error" class="error"data-cy="error-message"> {{ error }}</div>
    </div>
  </div>
 
</template>

<script>
import { useAuthStore } from '@/stores/auth';

export default {
  name: 'LoginPage',
  data() {
    return {
      username: '',
      password: '',
      error: '',
    };
  },
  methods: {
    async login() {
      this.error = '';
      const auth = useAuthStore();
      try {
        await auth.login(this.username, this.password);
        this.$router.push('/');
      } catch (e) {
        this.error = e.message;
      }
    },
  },
};
</script>

<style scoped>
.login-page {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 100vh;
  background: #ffffff;
}

.login-card {
  background: #fff;
  padding: 3rem;
  border-radius: 16px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
  width: 1000px;
  max-width: 90%;
}

.login-card h2 {
  font-size: 2.25rem;
  text-align: center;
}

.login-card input {
  padding: 1rem;
  background: #fffae6;
  border: 1px solid #ccc;
  border-radius: 9999px;
  outline: none;
  font-size: 1.125rem;
}

.login-card button {
  padding: 1rem;
  border: none;
  background: #0069d9;
  color: #fff;
  border-radius: 9999px;
  cursor: pointer;
  transition: background 0.2s ease;
  font-size: 1.125rem;
}
.login-card button:hover {
  background: #0053a6;
}

.error {
  color: red;
  text-align: center;
  font-size: 1rem;
}
</style>
