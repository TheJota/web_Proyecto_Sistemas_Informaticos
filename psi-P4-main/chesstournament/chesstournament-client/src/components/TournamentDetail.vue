<template>
  <main class="main-content">
    <!-- Header del torneo -->
    <div class="tournament-header">
      <h2 data-cy="tournament-title">Tournament: {{ tournament.name }}</h2>
      <button class="refresh-btn" @click="refreshPage">Refresh Page</button>
    </div>

    <!-- Instrucción general -->
    <p class="instructions">Click the sections below to expand/collapse the content.</p>

    <!-- SECCIÓN: Clasificación / Standings -->
    <section class="accordion-item">
      <h3 @click="toggleSection('standing')" :class="{ open: activeSection === 'standing' }"
        data-cy="standing-accordion-button">
        Standings
        <span class="icon">{{ activeSection === 'standing' ? '▴' : '▾' }}</span>
      </h3>

      <div v-if="activeSection === 'standing'" class="answer">
        <table class="games-table">
          <thead>
            <tr>
              <th>Rank</th>
              <th>Name</th>
              <th>Score</th>
              <th v-if="selectedList.includes('BU')">Buchholz</th>
              <th v-if="selectedList.includes('BC')">Buchholz Cut 1r</th>
              <th v-if="selectedList.includes('BA')">Buchholz Average</th>
              <th v-if="selectedList.includes('SB')">Sonneborn-Berger</th>
              <th v-if="selectedList.includes('WI')">No. wins</th>
              <th v-if="selectedList.includes('BT')">No. games played with black</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            <!-- Itera sobre los jugadores y muestra su posición -->
            <tr v-for="(player, rankindex) in tournament.players" :key="player.id"
              :data-cy="`ranking-${Number(rankindex) + 1}`">

              <td>{{ player.rank }} </td>
              <td>{{ player.name }}</td>
              <td>{{ player.score.toFixed(2) }}</td>
              <td v-if="selectedList.includes('BU')">{{ player.BU }}</td>
              <td v-if="selectedList.includes('BC')">{{ player.BC }}</td>
              <td v-if="selectedList.includes('BA')">{{ player.BA }}</td>
              <td v-if="selectedList.includes('SB')">{{ player.SB }}</td>
              <td v-if="selectedList.includes('WI')">{{ Number(player.WI).toFixed(2) }}</td>
              <td v-if="selectedList.includes('BT')">{{ Number(player.BT).toFixed(2) }}</td>


            </tr>

          </tbody>
        </table>
      </div>
    </section>

    <!-- SECCIÓN: Rondas y emparejamientos -->
    <section class="accordion-item">
      <h3 @click="toggleSection('rounds')" :class="{ open: activeSection === 'rounds' }">
        Pairings/Results
        <span class="icon">{{ activeSection === 'rounds' ? '▴' : '▾' }}</span>
      </h3>

      <div v-if="activeSection === 'rounds'" class="answer">
        <div class="round-info">
          <!-- Tipo de plataforma del torneo -->
          <p v-if="tournament.board_type" class="platform-info">
            {{ tournament.board_type === 'LIC' ? 'LICHESS' : 'OTB' }}
          </p>

          <!-- Instrucciones -->
          <p class="update-info">
            Press to update the game result. See the <RouterLink to="/faq">FAQ</RouterLink> for more information.
          </p>
        </div>

        <!-- Itera sobre las rondas -->
        <div v-for="(round, roundIndex) in tournament.rounds" :key="round.round_id" class="round-item">
          <h4 class="round-title" :data-cy="`round-${roundIndex+1}`" >{{  `round_${String(roundIndex+1).padStart(3, '0')}` }}</h4>

          <table class="games-table">
            <thead>
              <tr>
                <th>Table</th>
                <th>White</th>
                <th>Result</th>
                <th>Black</th>
                <th v-if="isAuthenticated">Result (Admin)</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="(game, index) in round.games" :key="game.game_id">
                <td>{{ index + 1 }}</td>
                <td>{{ game.white_name }}</td>

                <!-- Si el torneo es solo administrativo, muestra input manual -->
                <td v-if="tournament.only_administrative" class="manual-game-search">
                  <input id="manualGameId" v-model="manualGameId" class="manual-game-input" type="text"
                    placeholder="type game_id" />
                  <button @click="fetchGameById" class="submit-result-btn">Submit</button>
                </td>

                <!-- Si el juego ya tiene resultado -->
                <td v-else-if="game.result && game.result !== '*'" :data-cy="`input-${roundIndex + 1}-${index + 1}`">
                  {{ formatResult(game.result) }}
                </td>

                <td v-else>
                  <!-- Si no hay resultado y no es torneo administrativo -->
                  <select :value="tempResults[game.game_id] || ''"
                    @change="tempResults[game.game_id] = $event.target.value" class="result-select"
                    :data-cy="`select-${roundIndex + 1}-${index + 1}`">
                    <option value="">choose result</option>
                    <option value="1-0">White wins (1-0)</option>
                    <option value="0-1">Black wins (0-1)</option>
                    <option value="1/2-1/2">Draw (1/2-1/2)</option>
                  </select>

                  <button @click="submitResult(game.game_id, tempResults[game.game_id])" class="submituser-result-btn"
                    :data-cy="`button-${roundIndex + 1}-${index + 1}`">
                    Submit
                  </button>
                </td>

                <td>{{ game.black_name }}</td>

                <!-- Área exclusiva para administradores -->
                <td v-if="isAuthenticated">
                  <select :value="tempResults[game.game_id] || game.result || ''"
                    @change="tempResults[game.game_id] = $event.target.value" class="result-select">
                    <option value="">choose result</option>
                    <option value="1-0">White wins (1-0)</option>
                    <option value="0-1">Black wins (0-1)</option>
                    <option value="1/2-1/2">Draw (1/2-1/2)</option>
                  </select>
                  <button @click="submitAdminResult(game.game_id, tempResults[game.game_id])" class="submit-result-btn">
                    Submit
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </section>
  </main>
</template>

<script>
import { RouterLink } from 'vue-router';
import { useAuthStore } from '@/stores/auth';

export default {
  name: 'TournamentDetail',
  components: { RouterLink },

  data() {
    const id = this.$route.params.id;
    return {
      tournament: {
        id,
        name: '',
        players: [],
        rounds: []
      },
      activeSection: 'rounds',
      tempResults: {},
      manualGameId: '',
      selectedList: [],
    };
  },

  computed: {
    isAuthenticated() {
      return useAuthStore().isAuthenticated;
    }
  },

  mounted() {
    this.fetchTournament();
  },

  methods: {

    async fetchTournament() {
      const id = this.$route.params.id;

      try {
        const [tournamentData, rankingData, roundsData] = await Promise.all([
          this.fetchTournamentDetails(id),
          this.fetchRankingData(id),
          this.fetchRoundsData(id)
        ]);

        // Establece lista de criterios de desempate
        this.selectedList = tournamentData.rankingList ?? [];

        // Asigna datos del torneo
        const { name, board_type, only_administrative, tournament_speed } = tournamentData;
        this.tournament = {
          ...this.tournament,
          name,
          board_type,
          only_administrative,
          tournament_speed,
          players: rankingData
        };

        // Convierte resultados de rondas a array
        const roundsArray = Object.values(roundsData).map(({ round_id, round_name, games }) => ({
          round_id,
          round_name,
          games: Object.values(games).map(game => ({
            game_id: game.id,
            white_name: game.white_name,
            black_name: game.black_name,
            result: game.result,
            white_id: game.white,
            black_id: game.black,
            ranking_order: game.ranking_order
          }))
        }));

        // Ordena por ID
        this.tournament.rounds = roundsArray.sort((a, b) => a.round_id - b.round_id);

      } catch (error) {
        console.error('Error fetching tournament data:', error);
        this.error = 'Hubo un error al cargar los datos del torneo.';
      }
    },

    async fetchTournamentDetails(id) {
      const response = await fetch(`http://localhost:8000/api/v1/tournaments/${id}/`);
      if (!response.ok) throw new Error(`Error al obtener torneo: ${response.status}`);
      return await response.json();
    },

    async fetchRankingData(id) {
      const response = await fetch(`http://localhost:8000/api/v1/get_ranking/${id}/`);
      if (!response.ok) throw new Error(`Error al obtener ranking: ${response.status}`);
      return await response.json();
    },

    async fetchRoundsData(id) {
      const response = await fetch(`http://localhost:8000/api/v1/get_round_results/${id}/`);
      if (!response.ok) throw new Error(`Error al obtener rondas: ${response.status}`);
      return await response.json();
    },



  // Simplified result submission for admin
  async submitAdminResult(gameId, result) {
    if (!result) {
      console.error('No result selected');
      return;
    }

    const standardResult = this.convertToStandardResult(result);

    try {
      const response = await fetch(`http://localhost:8000/api/v1/admin_update_game/`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Token ${useAuthStore().token}`
        },
        body: JSON.stringify({
          game_id: gameId,
          otb_result: standardResult,
        })
      });

      if (!response.ok) {
        throw new Error(`Failed to update game result: ${response.status}`);
      }

      // Update local data
      this.updateGameResult(gameId, result);

      // Refresh tournament data
      await this.fetchTournament();
    } catch (error) {
      console.error('Error updating game result:', error);
    }
  },

  // Combined user result submission function
  async submitResult(gameId, result) {
    if (!result) {
      console.error('No result selected');
      return;
    }

    try {
      if (this.tournament.board_type === 'LIC') {
        // Lichess tournament
        await this.submitLichessResult(gameId, result);
      } else {
        // OTB tournament
        await this.submitOTBResult(gameId, result);
      }

      // Update local data
      this.updateGameResult(gameId, result);

      // Refresh tournament data
      await this.fetchTournament();
    } catch (error) {
      console.error('Error submitting result:', error);
    }
  },

  // Helper function for lichess tournaments
  async submitLichessResult(gameId, result) {
    const response = await fetch(`http://localhost:8000/api/v1/update_lichess_game/`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Token ${useAuthStore().token}`
      },
      body: JSON.stringify({
        game_id: gameId,
        result
      })
    });

    if (!response.ok) throw new Error(`LIC update failed: ${response.status}`);
    return response;
  },

  // Helper function for OTB tournaments
  async submitOTBResult(gameId, result) {
    const email = prompt('Please enter the email used to join this tournament:');
    if (!email) {
      alert('Email is required to submit your result.');
      throw new Error('Email required');
    }

    const standardResult = this.convertToStandardResult(result);

    const response = await fetch(`http://localhost:8000/api/v1/update_otb_game/`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        game_id: gameId,
        email: email,
        otb_result: standardResult,
      }),
    });

    if (!response.ok) throw new Error(`OTB update failed: ${response.status}`);
    return response;
  },

  // Convert UI result format to API format
  convertToStandardResult(result) {
    switch (result) {
      case '1-0': return 'w';
      case '0-1': return 'b';
      case '1/2-1/2': return '=';
      default: return result;
    }
  },

  // Update local game result data
  updateGameResult(gameId, result) {
    for (const round of this.tournament.rounds) {
      const game = round.games.find(g => g.game_id === gameId);
      if (game) {
        game.result = result;
        break;
      }
    }
  },

  toggleSection(section) {
    this.activeSection = (this.activeSection === section) ? null : section;
  },

  refreshPage() {
    window.location.reload();
  },

  formatResult(result) {
    switch (result) {
      case "1-0": return "1-0";
      case "0-1": return "0-1";
      case "1/2-1/2": return "½-½";
      case "w": return "1-0";
      case "b": return "0-1";
      case "=": return "½-½";
      case "*": return "–";
      default: return "–";
    }
  },


  fetchGameById() {
    
  }
},
};
</script>

<style scoped>
.tournament-detail {
  font-family: sans-serif;
  background: #f9f9f9;
  color: #333;
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.main-content {
  flex: 1;
  padding: 2rem;
  width: 100%;
  margin: 0 auto;
}

.tournament-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
}

h2 {
  font-size: 1.8rem;
  margin-bottom: 0;
  color: #2c3e50;
}

.refresh-btn {
  padding: 0.5rem 1rem;
  background-color: blue;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
}

.refresh-btn:hover {
  background-color: darkblue;
}

.instructions {
  color: #666;
  margin-bottom: 1.5rem;
}

.tabs {
  display: flex;
  margin-bottom: 1rem;
  border-bottom: 1px solid #ddd;
}

.tabs button {
  padding: 0.75rem 1.5rem;
  background: none;
  border: none;
  cursor: pointer;
  font-size: 1rem;
  position: relative;
  margin-right: 0.5rem;
}

.tabs button.active {
  font-weight: bold;
  color: #28a745;
  border-bottom: 2px solid #28a745;
}

.tab-content {
  background: white;
  padding: 2rem;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.standing-section,
.rounds-section {
  padding-top: 1rem;
}

.standing-item,
.round-item {
  margin-bottom: 1rem;
  padding: 0.5rem;
}

.round-info {
  margin-bottom: 1.5rem;
  width: 100%;
}

.platform-info {
  font-weight: bold;
  font-size: 2rem;
  margin-bottom: 0.5rem;
}

.update-info {
  color: #666;
  font-size: 0.9rem;
}

.round-title {
  margin: 1rem 0;
  font-size: 1.5rem;
  font-weight: bold;
  color: #2c3e50;
}

.games-table {
  width: 100%;
  border-collapse: collapse;
  margin-top: 1rem;
}

.games-table th,
.games-table td {
  padding: 1rem;
  text-align: left;
  border-bottom: 1px solid #ddd;
}

.games-table th {
  background-color: #f2f2f2;
  font-weight: bold;
}

.result-select {
  padding: 0.25rem;
  border-radius: 4px;
  border: 1px solid #ddd;
}

.accordion-item {
  background: white;
  padding: 1rem;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  margin-bottom: 2rem;
  width: 100%;
  box-sizing: border-box;
}

.accordion-item h3 {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1.5rem 0;
  margin: 0;
  cursor: pointer;
  font-weight: normal;
  font-size: 1.1rem;
}

.accordion-item h3.open {
  background-color: #e8e6ff;
}

.accordion-item .icon {
  color: #888;
  font-size: 1.2rem;
}

.answer {
  padding: 0 0 1.5rem;
  line-height: 1.6;
}


.tabs,
.tab-content {
  display: none;
}

.result-controls {
  display: flex;
  gap: 0.5rem;
  align-items: center;
}

.submit-result-btn {
  padding: 0.25rem 0.5rem;
  background-color: #28a745;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 0.8rem;
}

.submit-result-btn:hover {
  background-color: #218838;
}

.submituser-result-btn {
  padding: 0.25rem 0.5rem;
  background-color: blue;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 0.8rem;
}

.submituser-result-btn:hover {
  background-color: blue;
}

.manual-game-input {
  padding: 0.25rem;
  border-radius: 4px;
  border: 1px solid #ddd;
  margin-right: 0.5rem;
}
</style>