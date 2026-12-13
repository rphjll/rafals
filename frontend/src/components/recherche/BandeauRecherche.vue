<script setup lang="ts">
// Le bandeau vert de l'accueil (grande maquette) : la recherche et les services. Un prestataire voit d'abord sa journée ;
// son bandeau, plus court, est en bas de la page (12/12/2026, RM-ACCUEIL-IHM.md).
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useMetiers } from '../../composables/useMetiers'
import AppIcone from '../ui/AppIcone.vue'

defineProps<{ titre: string; texte?: string; bonjour?: string; court?: boolean }>()
const routeur = useRouter()
const { dossiers, chargerDossiers } = useMetiers()
onMounted(() => chargerDossiers().catch(() => {}))
const services = computed(() => dossiers.value.slice(0, 6))

// La recherche ouvre « Trouver » avec le texte tapé ; un service ouvre « Trouver » sur ce service
const cherche = ref('')
function chercher() {
  routeur.push({ path: '/trouver', query: cherche.value.trim() ? { q: cherche.value.trim() } : {} })
}
</script>

<template>
  <section class="hero">
    <span class="forme f1" /><span class="forme f2" /><span class="forme f3" />
    <p v-if="bonjour" style="font-weight: 600; opacity: 0.9">{{ bonjour }}</p>
    <h2 v-if="court">{{ titre }}</h2>
    <h1 v-else>{{ titre }}</h1>
    <p v-if="texte">{{ texte }}</p>
    <form class="recherche" @submit.prevent="chercher">
      <input v-model="cherche" placeholder="Plombier, ménage, cours de maths…" aria-label="Que cherchez-vous ?" enterkeyhint="search" />
      <button class="btn" type="submit"><AppIcone nom="trouver" />Chercher</button>
    </form>
    <div v-if="services.length && !court" class="chips" style="margin-top: 14px">
      <button v-for="d in services" :key="d.id" type="button" class="chip" @click="routeur.push({ path: '/trouver', query: { dossier: String(d.id) } })">
        {{ d.nom }}
      </button>
    </div>
  </section>
</template>
