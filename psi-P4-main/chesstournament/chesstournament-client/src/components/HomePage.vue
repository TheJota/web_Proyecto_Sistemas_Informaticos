<template>
  <section class="intro">
    <div v-if="isAuthenticated" data-cy="admin-log">
      <p>Hello, you are logged in as an administrator. Remember, with great power comes great responsibility.<br>

        As an administrator, you can create tournaments and edit or update the results of games, rounds, and
        tournaments.<br>

        To create a new tournament, press the <b style="font-weight: bold;">"Create Tournament"</b> button. To edit or
        update games, rounds, or
        tournaments, select the desired tournament.<br></p>
      <div class="button-container">
        <RouterLink to="/createtournament" class="create-btn" data-cy="create-Tournament-button">CREATE TOURNAMENT
        </RouterLink>
      </div>
    </div>
    <div v-else>
      <img src="@/assets/PSI_logo.png" alt="PSI Logo" class="logo" />
      <h2>Welcome to the Chess Tournament Database</h2>
      <p>This database allows players to update their game results. To create tournaments, you need an administrative
        account, but anyone can report results.</p>
      <p>Use the search to find tournaments by name. For more info, visit the <RouterLink to="/faq">FAQ</RouterLink>
        section.</p>
    </div>

  </section>

  <!-- CONTENT -->
  <section class="main">
    <div class="card-container">
      <!-- TOURNAMENTS -->
      <div class="card dark">
        <h3>Tournaments</h3>
        <table>
          <thead>
            <tr>
              <th>Name</th>
              <th>Date</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="(t, index) in recentTournaments" :key="t.id">
              <td :data-cy="t.name">

                <a :href="'/tournamentdetail/' + t.id"
                  :data-cy="`tournament_name_${t.name.split('_')[2]}_${t.name.split('_')[3]}`">
                  {{ t.name }}
                </a>
              </td>

              <td>{{ t.start_date }}</td>
            </tr>
          </tbody>
        </table>
        <div class="pagination">
          <button @click="loadTournaments(tournamentPage.previous)" :disabled="!tournamentPage.previous"
            data-cy="previous-button">Previous</button>
          <button @click="loadTournaments(tournamentPage.next)" :disabled="!tournamentPage.next"
            data-cy="next-button">Next</button>
        </div>
      </div>

      <!-- SEARCH -->
      <div class="card light">
        <h3>Search</h3>
        <div class="search-bar">
          <input v-model="search" @keyup.enter="fetchTournaments" placeholder="Tournament name..."
            data-cy="input-search" />
          <button @click="fetchTournaments" data-cy="submit-search">Search</button>
        </div>
        <div v-if="error" class="error">{{ error }}</div>
        <table v-if="tournaments.length">
          <thead>
            <tr>
              <th>Name</th>
              <th>Date</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="(t, index) in tournaments" :key="t.id">
              <td>
                <a :href="'/tournamentdetail/' + t.id" :data-cy="`search-${t.name}`">
                  {{ t.name }}
                </a>
              </td>

              <td>{{ t.start_date }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </section>

</template>

<script>
import { RouterLink } from 'vue-router';
import { useAuthStore } from '@/stores/auth';

export default {
  name: 'HomePage',
  components: { RouterLink },
  data() {
    return {
      recentTournaments: [],
      tournaments: [],
      search: '',
      error: null,
      baseUrl: 'http://localhost:8000/api/v1/',
      tournamentPage: {
        next: null,
        previous: null,
      },
    };
  },
  mounted() {
    this.loadTournaments();
  },
  computed: {
    isAuthenticated() {
      return useAuthStore().isAuthenticated;
    },
  },
  methods: {
    async loadTournaments(url = null) {
      const target = url || this.baseUrl + 'tournaments/?page_size=5';
      try {
        const response = await fetch(target);
        const data = await response.json();
        this.recentTournaments = data.results;
        this.tournamentPage.next = data.next;
        this.tournamentPage.previous = data.previous;
      } catch {
        this.error = 'Failed to load tournaments';
      }
    },
    async fetchTournaments() {
      if (!this.search.trim()) {
        this.tournaments = [];
        return;
      }
      try {
        const response = await fetch(this.baseUrl + 'searchTournaments/', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ search_string: this.search }),
        });
        const data = await response.json();
        this.tournaments = data;
        this.error = null;
      } catch {
        this.error = 'Failed to search tournaments';
      }
    },
  },
};
</script>

<style scoped>
.intro {
  width: 100%;
  margin: 2rem auto;
  background: #f0f0f0;
  padding: 2rem;
  border-radius: 10px;
  text-align: center;
}

.intro h2 {
  font-size: 1.8rem;
  margin-bottom: 1rem;
}

.button-container {
  margin-top: 25px;
  width: 100%;
  display: flex;
  justify-content: center;
}

.create-btn {
  background: blue;
  padding: 0.5rem 1rem;
  border-radius: 999px;
  color: white;
  display: block;
  width: 80%;

}

.main {
  padding: 1rem 0;
  display: flex;
  justify-content: center;
}

.card-container {
  display: flex;
  flex-wrap: wrap;
  gap: 2rem;
  width: 100%;
  padding: 0 2rem;
  justify-content: center;
}

.card {
  padding: 1.5rem;
  border-radius: 8px;
  flex: 1 1 45%;
  min-width: 300px;
  max-width: 600px;
  width: 100%;
}

.dark {
  background: #191a19;
  color: white;
}

.light {
  background: #fff;
  border: 1px solid #ddd;
}

table {
  width: 100%;
  border-collapse: collapse;
  margin-top: 1rem;
}

th,
td {
  padding: 0.5rem;
  border-bottom: 1px solid #ccc;
}

.dark th,
.dark td {
  border-color: #444;
}

a {
  color: #32df1b;
  text-decoration: none;
}

a:hover {
  text-decoration: underline;
}

.search-bar {
  display: flex;
  gap: 0.5rem;
  margin-bottom: 1rem;
}

.search-bar input {
  flex: 1;
  padding: 0.5rem;
}

.search-bar button {
  padding: 0.5rem 1rem;
}

.error {
  color: red;
  font-size: 0.9rem;
  margin-bottom: 1rem;
}

.pagination {
  margin-top: 1rem;
  display: flex;
  justify-content: space-between;
}

.logo {
  width: 80px;
  margin-bottom: 1rem;
}
</style>
