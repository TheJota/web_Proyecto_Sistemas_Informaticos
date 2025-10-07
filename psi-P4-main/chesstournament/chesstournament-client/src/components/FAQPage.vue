<template>


    <main class="faq-content">
        <h2>FAQ</h2>

        <section class="faq-item" v-for="(item, index) in faqItems" :key="index">
            <h3 @click="toggle(index)" :class="{ open: openIndex === index }">
                {{ item.question }}
                <span class="icon">{{ openIndex === index ? '▴' : '▾' }}</span>
            </h3>

            <transition name="fade">
                <div v-if="openIndex === index" class="answer" v-html="item.answer" />
            </transition>
        </section>
    </main>

</template>

<script setup>
import { ref } from 'vue';
import { RouterLink } from 'vue-router';
import { useAuthStore } from '@/stores/auth';


const authStore = useAuthStore();
const isAuthenticated = ref(authStore.isAuthenticated);

const openIndex = ref(null);
function toggle(index) {
    openIndex.value = openIndex.value === index ? null : index;
}


const faqItems = [
    {
        question: 'How can players update the result of a game?',
        answer: `
            <p>Go to the tournament page, open the "pairing/results" tab, provide de lichess game id in the input field (for lichess games) or select the result from the dropdown list (for OTB games) and then click on the icon.</p>
        `
    },
    {
        question: 'How can administrators add players to a tournament?',
        answer: `
            <p>Players are added using the CSV file format. Comma-separated values (CSV) is a text format that uses commas to separate values, and newlines to separate records. The first row of the CSV file must contain the column names.<br><br>
            
            The column names must match the fields of the player. The more common fields are: <i>name</i>, <i>email</i>, <i>lichess_username</i>.<br><br>
            
            For lichess tournaments, the <i>lichess_username</i> is required. For OTB tournaments, the <i>name</i> and <i>email</i> are required.<br><br>
            
            For lichess tournaments, the <i>lichess_username</i> will be checked again lichess database and the player ranking will be retrieved. For OTB tournaments, the email will be used as user password.<br><br></p>
            
            <div class="example">
                <p>example lichess tournament</p>
<pre><span style="color: red;"> lichess_username <br> username1<br> username2<br> username3 </span></pre>
            </div>
            <div class="example">
                <p>example OTB tournament</p>
<pre><span style="color: red;"> name, email <br> name 1 familyname1, name1@gmail.com<br> name 2 familyname2, name2@gmail.com<br> name 3 familyname3, name3@gmail.com</pre>          </span>  </div>
        `
    },

];
</script>

<style scoped>
.faq-content {
    padding: 2rem;
    max-width: 1200px;
    margin: 0 auto;
    width: 100%;
    flex: 1;
}

h2 {
    font-size: 2rem;
    margin-bottom: 2rem;
}

.faq-item {
    border-bottom: 1px solid #ddd;
    margin-bottom: 0;
}

.faq-item:last-child {
    border-bottom: none;
}

.faq-item h3 {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 0.5rem 0;
    margin: 0;
    cursor: pointer;
    font-weight: normal;
    font-size: 1.1rem;
}

.faq-item h3.open {
    background-color: #e8e6ff;

}

.faq-item .icon {
    color: #888;
    font-size: 1.2rem;
}

.answer {
    padding: 0 0 1.5rem;
    line-height: 1.6;
}

.answer p {
    margin-bottom: 1rem;
    line-height: 1.5;
}

.answer p:last-child {
    margin-bottom: 0;
}

.example {
    margin-top: 1rem;

}

.example p {
    margin-bottom: 0.5rem;
}

pre {
    background: #2d2d2d;
    color: red;
    padding: 1rem;
    border-radius: 4px;
    overflow-x: auto;
    font-family: 'Courier New', Courier, monospace;
    font-size: 0.9rem;
    margin-top: 0.5rem;
}


.fade-enter-active,
.fade-leave-active {
    transition: all 0.3s ease;
}

.fade-enter-from,
.fade-leave-to {
    opacity: 0;
    max-height: 0;
}

.fade-enter-to,
.fade-leave-from {
    opacity: 1;
    max-height: 500px;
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

    .faq-content {
        padding: 1rem;
    }
}
</style>