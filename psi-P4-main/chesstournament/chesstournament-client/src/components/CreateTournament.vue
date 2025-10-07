<template>

    <section class="main-content">
        <h2>Create Tournament</h2>

        <form @submit.prevent="submitForm" class="tournament-form">

            <!-- Tournament Name -->
            <div class="form-group">
                <label for="tournament-name">Tournament Name</label>
                <input id="tournament-name" v-model="formData.name" required placeholder="My tournament name"
                    data-cy="name-cypress-test">
                <p class="hint">Tournament full name</p>
            </div>

            <!-- Game Update Permission -->
            <div class="form-group checkbox-group">
                <input type="checkbox" id="admin-update-only" v-model="formData.only_administrative"
                    data-cy="only_administrative-cypress-test">
                <label for="admin-update-only">Only administrator can update games</label>
                <p class="hint">Set to false if users can update names. Otherwise only administrator can input the
                    game results.</p>
            </div>

            <!-- Pairing System -->
            <div class="form-group">
                <label for="pairing-system">Pairing System</label>
                <select id="pairing-system" v-model="formData.tournament_type" required
                    data-cy="single_round_robin-cypress-test" @click="pairingSystemClicked = true">
                    <option value="SR">Single Round Robin</option>
                    <option value="DR">Double Round Robin</option>
                    <option value="DD">Double Round Robin (same day)</option>
                    <option value="SW">Swiss</option>
                </select>
                <p class="hint">Select the pairing system (swiss, round robin, etc.)</p>
                <p v-if="pairingSystemClicked && !formData.tournament_type" class="pairing-required">
                    Pairing system is required.
                </p>
            </div>

            <!-- Board Type -->
            <div class="form-group">
                <label for="board-type">Board Type</label>
                <select id="board-type" v-model="formData.board_type" required data-cy="boardtype-cypress-test"
                    @click="boardTypeClicked = true">
                    <option value="LIC">Lichess (LIC)</option>
                    <option value="OTB">Over-the-Board (OTB)</option>
                </select>
                <p class="hint">Games played on lichess, OTB, etc.</p>
                <p v-if="boardTypeClicked && !formData.board_type" class="pairing-required">
                    Board type is required.

                </p>
            </div>



            <!-- Points System -->
            <div class="form-group">
                <label>Points Awarded to player if:</label>
                <div class="points-grid">
                    <div class="points-header">
                        <span>Wins</span>
                        <span>Draws</span>
                        <span>Loses</span>
                    </div>
                    <div class="points-values">
                        <input type="number" v-model="formData.points_win" step="0.1" min="0" required
                            class="no-spinner">
                        <input type="number" v-model="formData.points_draw" step="0.1" min="0" required
                            class="no-spinner">
                        <input type="number" v-model="formData.points_loss" step="0.1" min="0" required
                            class="no-spinner">
                    </div>
                </div>
            </div>


            <!-- Ranking Methods -->
            <div class="form-group">
                <label>Ranking method used in the tournament:</label>
                <p class="hint">Select ranking methods in the order in which they should be applied</p>
                <div class="ranking-methods-box">
                    <div class="ranking-methods">
                        <label v-for="method in rankingMethods" :key="method.value" class="ranking-option">
                            <input type="checkbox" v-model="formData.ranking_methods" :value="method.value"
                                :id="`-option-${method.value.toLowerCase()}`">
                            {{ method.label }}
                        </label>
                    </div>
                </div>

            </div>

            <!-- Order of Selection Display -->
            <div class="form-group">

                <p id="ranking-order">Order in which ranking methods are applied: [{{ formData.ranking_methods.join(',')
                    || '' }}]
                </p>
            </div>

            <!-- Tournament category  -->
            <div class="form-group">
                <label for="tournament-type">Tournament category</label>
                <select id="tournament-type" v-model="formData.tournament_speed" required
                    data-cy="tournament_speed-cypress-test">
                    <option value="CL">Classical</option>
                    <option value="rapid">Rapid</option>
                    <option value="blitz">Blitz</option>
                    <option value="bullet">Bullet</option>
                </select>
                <p class="hint">Speed category of the tournament (classical: long games, bullet: very fast games)</p>
            </div>

            <!-- Players -->
            <div class="form-group">
                <label for="players">Players</label>
                <textarea id="input_9" v-model="formData.players" rows="6"
                    placeholder="Introduce players in the CSV format (see FAQ for details). Do NOT add trailing spaces"></textarea>
                <p class="hint">List of players participating in the tournament. Format should follow CSV standard with
                    column headers.</p>
            </div>


            <div class="form-group">
                <p id="csv-format">Examples of CSV format are available in the FAQ:
                    <RouterLink to="/faq" class="blue-link">how can I add players to a tournament</RouterLink>
                </p>
            </div>


            <div v-if="errorMessage" class="error-message">{{ errorMessage }}</div>
        </form>
    </section>


</template>

<script>
import { RouterLink } from 'vue-router';
import { useAuthStore } from '@/stores/auth';

export default {
    name: 'CreateTournament',
    components: { RouterLink },
    data() {
        return {
            pairingSystemClicked: false,
            boardTypeClicked: false,

            formData: {
                name: '',
                only_administrative: false,
                tournament_type: '',
                board_type: '',
                lichess_username: '',
                points_win: 1.0,
                points_draw: 0.5,
                points_loss: 0.0,
                ranking_methods: [],
                tournament_speed: '',
                players: ''
            },

            rankingMethods: [
                { value: 'BU', label: 'Buchholz (BU)' },
                { value: 'BC', label: 'Buchholz cut 1 (BC)' },
                { value: 'BA', label: 'Buchholz average (BA)' },
                { value: 'SB', label: 'Sonneborn-Berger (SB)' },
                { value: 'WI', label: 'Number of wins (WI)' },
                { value: 'BT', label: 'Number of games played as black (BT)' }
            ],

            errorMessage: ''
        };
    },
    computed: {
        isAuthenticated() {
            return useAuthStore().isAuthenticated;
        }
    },
    mounted() {
        if (!this.isAuthenticated) {
            this.$router.push('/login');
        }
    },
    methods: {

        parsePlayers() {
            const lines = this.formData.players.trim().split('\n');


            // Si no hay al menos dos líneas (cabecera + datos), retorna array vacío
            if (lines.length < 2) return [];

            // Obtenemos la cabecera
            const header = lines[0].split(',').map(item => item.trim());

            // Si la cabecera tiene "name" y "email", procesamos los datos con ambos campos
            if (header.length === 2 && header[0] === 'name' && header[1] === 'email') {
                const playersArray = lines.slice(1).map(player => {
                    const [name, email] = player.split(',').map(item => item.trim());
                    return { name, email };
                });

                return playersArray;
            }

            // Si la cabecera tiene "lichesussername" (y solo esa columna), procesamos solo con el nombre
            if (header.length === 1 && header[0].trim().toLowerCase() === 'lichess_username') {

                const playersArray = lines.slice(1).map(player => {
                    const name = player.trim();
                    return { name };
                }).filter(p => p.name);

                return playersArray;
            }

            this.errorMessage = 'CSV format invalid. The header should be either "name, email" or "lichess_username".';
            return [];

        },



        async submitForm() {



            this.errorMessage = '';

            if (this.formData.ranking_methods.length === 0) {
                this.errorMessage = 'Please select at least one ranking method';
                return;
            }

            try {
                const formDataToSend = { ...this.formData };
                formDataToSend.players = this.parsePlayers();

                 

                const response = await fetch('http://localhost:8000/api/v1/tournament_create/', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'Authorization': `Token ${useAuthStore().token}`
                    },
                    body: JSON.stringify(formDataToSend)
                });

                let data;
                try {
                    data = await response.json();
                } catch (jsonError) {
                    console.error('Error parsing JSON:', jsonError);
                    throw new Error('Invalid JSON response from server');
                }

                if (!response.ok) {
                    throw new Error(data.detail || data.message || 'Failed to create tournament');
                }


                this.$router.push(`/tournamentdetail/${data.id}`);

            } catch (error) {
                this.errorMessage = error.message || 'An error occurred while creating the tournament';
            }

        },

    }
};
</script>

<style scoped>
.main-content {
    padding: 2rem;
    width: 100%;
}

h2 {
    font-size: 1.8rem;
    font-weight: bold;
    margin-bottom: 1.5rem;
    text-align: center;
}

.tournament-form {
    background: white;
    padding: 2rem;
    border-radius: 8px;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
    width: 100%;
    max-width: 1000px;
    margin: 0 auto;
    min-width: 800px;
}

.form-group {
    margin-bottom: 1.5rem;
}

label {
    display: block;
    margin-bottom: 0.5rem;
    font-weight: bold;
}

input[type="text"],
input[type="number"],
select {
    width: 100%;
    padding: 0.75rem;
    border: 1px solid #ddd;
    border-radius: 4px;
    font-size: 1rem;
}

input[type="checkbox"],
input[type="radio"] {
    margin-right: 0.5rem;
}

.checkbox-group label {
    display: inline;
    font-weight: normal;
}

.hint {
    font-size: 0.8rem;
    color: #666;
    margin-top: 0.25rem;
}

.radio-group {
    display: flex;
    gap: 1rem;
}

.radio-group label {
    display: flex;
    align-items: center;
    font-weight: normal;
}

.points-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 1rem;
    margin-top: 0.5rem;
}

.points-header {
    grid-row: 1;
    display: flex;
    justify-content: space-between;
    font-weight: bold;
}

.points-values {
    grid-row: 2;
    display: flex;
    justify-content: space-between;
}

.points-values input {
    width: 30%;
}

.ranking-methods {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 0.5rem;
    margin-top: 0.5rem;
}

.ranking-methods label {
    display: flex;
    align-items: center;
    font-weight: normal;
}

.form-actions {
    display: flex;
    justify-content: flex-end;
    gap: 1rem;
    margin-top: 2rem;
}

button {
    padding: 0.75rem 1.5rem;
    border: none;
    border-radius: 4px;
    cursor: pointer;
    font-size: 1rem;
}

button[type="submit"] {
    background-color: blue;
    color: white;
}

button[type="submit"]:disabled {
    background-color: #cccccc;
    cursor: not-allowed;
}

button[type="button"] {
    background-color: #f0f0f0;
}

.error-message {
    color: #dc3545;
    margin-top: 1rem;
}

.success-message {
    color: #28a745;
    margin-top: 0.5rem;
    font-size: 0.9rem;
}


.no-spinner::-webkit-inner-spin-button,
.no-spinner::-webkit-outer-spin-button {
    -webkit-appearance: none;
    margin: 0;
}

.ranking-methods-box {
    border: 1px solid #ccc;
    border-radius: 6px;
    padding: 12px;
    background-color: #f9f9f9;
    margin-top: 8px;
}

.ranking-methods {
    display: flex;
    flex-direction: column;
    gap: 8px;
}

.ranking-option {
    display: flex;
    align-items: center;
    gap: 8px;
}

.blue-link {
    color: #1a73e8;
    text-decoration: none;
    font-weight: bold;
}

.blue-link:hover {
    text-decoration: underline;
    color: #0d47a1;
}

.pairing-required {
    color: red;
    font-size: 0.9rem;
    margin-top: 0.5rem;
}
</style>