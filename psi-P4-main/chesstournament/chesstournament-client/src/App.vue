<template>
  <div id="app">
    <header class="navbar">
      <h1>Chess-T-DB</h1>
      <nav>
        <RouterLink to="/">Home</RouterLink>
        <RouterLink to="/login" :class="{ disabled: isAuthenticated }"data-cy="login-cypress-test" >Admin Log-in</RouterLink>
        <RouterLink to="/logout" @click.prevent="handleLogout" :class="{ disabled: !isAuthenticated }" data-cy="logout-cypress-test">Log-Out</RouterLink>
        <RouterLink to="/faq">FAQ</RouterLink>
      </nav>
    </header>
    <main class="main-content">

    <RouterView />
  </main>
    <footer>
      © 2025 Jose Maria Leon, Sofia Garcia
    </footer>
  </div>
</template>

<script>
import { useAuthStore } from '@/stores/auth';
import { ref, watch } from 'vue';

export default {
  name: 'App',
  setup() {
    const authStore = useAuthStore();
    const isAuthenticated = ref(authStore.isAuthenticated);

    // Actualizar el estado de autenticación cuando cambie
    watch(() => authStore.isAuthenticated, (newVal) => {
      isAuthenticated.value = newVal;
    });

    const handleLogout = async () => {
      if (isAuthenticated.value) {
        await authStore.logout();
      }
    };

    return {
      isAuthenticated,
      handleLogout,
    };
  },
};
</script>

<style>
html, body, #app {
  margin: 0;
  padding: 0;
  height: 100%;
  width: 100%;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
  background-color: #f5f5f5;
  color: #222;
}

#app {
  display: flex;
  flex-direction: column;
  width: 100%;
}

.navbar {
  background: #1f1f1f;
  color: white;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1rem 2rem;
}

.navbar nav a {
  margin-left: 1rem;
  color: #ccc;
  text-decoration: none;
}

.navbar nav a:hover {
  color: white;
  text-decoration: underline;
}

.navbar .disabled {
  color: #555;
  pointer-events: none;
}

.main-content {
  flex: 1;
  padding: 2rem;
  background-color: #ffffff;
}


footer {
  text-align: center;
  padding: 0.5rem;
  background: #1f1f1f;
  color: white;
  margin-top: auto;
  width: 100%;
}

* {
  box-sizing: border-box;
}

@media (max-width: 768px) {
  .navbar {
    flex-direction: column;
    padding: 1rem;
  }

  .navbar nav {
    margin-top: 1rem;
    flex-wrap: wrap;
    justify-content: center;
  }
}
</style>