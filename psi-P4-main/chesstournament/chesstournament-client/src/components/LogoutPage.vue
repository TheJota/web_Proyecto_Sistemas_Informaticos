<template>
    <div class="logout-page" data-cy="logoutPage">
      <div class="logout-card">
        <h2>Log Out</h2>
        <p>You will be redirected to home in {{ countdown }} seconds</p>
      </div>
    </div>
  </template>
  
  <script>
  import { useAuthStore } from '@/stores/auth';
  export default {
    name: 'LogoutPage',
    data() {
      return {
        countdown: 5,
      };
    },
    async mounted() {
      const auth = useAuthStore();
  
      try {
        await auth.logout();
      } catch (e) {
        console.error('Logout error:', e);
      }
   
      this.startCountdown();
    },
    methods: {
      startCountdown() {
        const timer = setInterval(() => {
          this.countdown--;
          if (this.countdown <= 0) {
            clearInterval(timer);
            this.$router.push('/');
          }
        }, 1000);
      },
    },
  };
  </script>
  
  <style scoped>
  .logout-page {
    display: flex;
    justify-content: center;
    align-items: center;
    background: #ffffff;
    padding: 2rem;
    box-sizing: border-box;
  }
  .logout-card {
    background: #fff;
    padding: 3rem 4rem;
    border-radius: 16px;
    box-shadow: 0 6px 16px rgba(0, 0, 0, 0.15);
    text-align: center;
    width:80%;
    max-width: 800px;
  }
  .logout-card h2 {
    margin-bottom: 2rem;
    font-size: 3rem;
    margin: 0 auto;
  }
  .logout-card p {
    color: #555;
    font-size: 1.25rem;
  }
  </style>
  