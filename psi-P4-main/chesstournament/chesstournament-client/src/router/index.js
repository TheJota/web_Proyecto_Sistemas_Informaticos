import { createRouter, createWebHistory } from 'vue-router'
import HomePage from '../components/HomePage.vue'
import LoginPage from '@/components/LoginPage.vue'; 
import LogoutPage from '@/components/LogoutPage.vue';
import CreateTournament from '@/components/CreateTournament.vue';
import FAQPage from '@/components/FAQPage.vue';
import TournamentDetail from '@/components/TournamentDetail.vue'; // Importar TournamentDetail

const routes = [
  {
    path: '/',
    name: 'home',
    component: HomePage,
  },
  {
    path: '/login',
    name: 'login',
    component: LoginPage,
  },
  {
    path: '/logout',
    name: 'logout',
    component: LogoutPage,
  },
  {
    path: '/createtournament',
    name: 'createTournament',
    component: CreateTournament,
    meta: { requiresAuth: true } 
  },
  {
    path: '/faq',
    name: 'faq',
    component: FAQPage,
  },
  {
    path: '/tournamentdetail/:id', 
    name: 'TournamentDetail',
    component: TournamentDetail,
    props: true 
  },

];

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes,
})

export default router
