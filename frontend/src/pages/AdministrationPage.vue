<script setup lang="ts">
// Administration (.doc/ihm/RM-ADMINISTRATION-IHM.md) : les onglets et le contrôle d'accès.
// Chaque onglet est un fichier de components/admin/.
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { appelerServeur } from '../api'
import OngletAbsences from '../components/admin/OngletAbsences.vue'
import OngletAccords from '../components/admin/OngletAccords.vue'
import OngletCommunications from '../components/admin/OngletCommunications.vue'
import OngletComptes from '../components/admin/OngletComptes.vue'
import OngletJournal from '../components/admin/OngletJournal.vue'
import OngletMetiers from '../components/admin/OngletMetiers.vue'
import OngletMotsInterdits from '../components/admin/OngletMotsInterdits.vue'
import OngletProblemesDevis from '../components/admin/OngletProblemesDevis.vue'
import OngletPrestataires from '../components/admin/OngletPrestataires.vue'
import OngletReservations from '../components/admin/OngletReservations.vue'
import OngletRetours from '../components/admin/OngletRetours.vue'
import OngletSignalements from '../components/admin/OngletSignalements.vue'
import OngletSuspensions from '../components/admin/OngletSuspensions.vue'
import OngletTableauDeBord from '../components/admin/OngletTableauDeBord.vue'
import OngletTousLesPaiements from '../components/admin/OngletTousLesPaiements.vue'
import OngletPropositions from '../components/admin/OngletPropositions.vue'
import OngletPromotions from '../components/admin/OngletPromotions.vue'
import AppBouton from '../components/ui/AppBouton.vue'
import AppCarte from '../components/ui/AppCarte.vue'
import AppOnglets from '../components/ui/AppOnglets.vue'
import { useCompte } from '../composables/useCompte'

const routeur = useRouter()
const route = useRoute()
const { compte, chargementFait } = useCompte()

// 5 parties au lieu de 17 onglets à la suite (12/12/2026) ; les anciennes adresses (?onglet=signalements, ouverte par la
// notification « Compte signalé plusieurs fois », lot 18.2) mènent toujours au bon endroit.
const parties = [
  {
    id: 'a-traiter', texte: 'À traiter', onglets: [
      { id: 'tableau', texte: 'Tableau de bord', composant: OngletTableauDeBord },
      { id: 'accords', texte: 'Accords des parents', composant: OngletAccords },
      { id: 'suspensions', texte: 'Comptes suspendus', composant: OngletSuspensions },
      { id: 'signalements', texte: 'Signalements', composant: OngletSignalements },
      { id: 'absences', texte: 'Absences contestées', composant: OngletAbsences },
      { id: 'devis', texte: 'Problèmes de devis', composant: OngletProblemesDevis },
      { id: 'propositions', texte: 'Métiers proposés', composant: OngletPropositions },
    ],
  },
  {
    id: 'comptes', texte: 'Comptes', onglets: [
      { id: 'comptes', texte: 'Tous les comptes', composant: OngletComptes },
      { id: 'prestataires', texte: 'Prestataires', composant: OngletPrestataires },
    ],
  },
  {
    id: 'activite', texte: 'Activité', onglets: [
      { id: 'reservations', texte: 'Réservations', composant: OngletReservations },
      { id: 'communications', texte: 'Communications', composant: OngletCommunications }, // lot 19.4
      { id: 'promotions', texte: 'Promotions', composant: OngletPromotions }, // lot 18.4
      { id: 'retours', texte: 'Retours', composant: OngletRetours },
    ],
  },
  { id: 'argent', texte: 'Argent', onglets: [{ id: 'paiements', texte: 'Paiements', composant: OngletTousLesPaiements }] },
  {
    id: 'reglages', texte: 'Réglages', onglets: [
      { id: 'metiers', texte: 'Métiers', composant: OngletMetiers },
      { id: 'mots', texte: 'Mots interdits', composant: OngletMotsInterdits },
      { id: 'journal', texte: 'Journal', composant: OngletJournal },
    ],
  },
]
// L'adresse décide de tout : ?onglet=metiers → partie « Réglages », onglet « Métiers »
const partie = computed(() => parties.find((p) => p.onglets.some((o) => o.id === route.query.onglet)) ?? parties[0])
const onglet = computed(() => partie.value.onglets.find((o) => o.id === route.query.onglet) ?? partie.value.onglets[0])
const aller = (id: string) => routeur.replace({ query: { onglet: id } })
const ongletActif = computed({ get: () => onglet.value.id, set: aller })

// Compteurs orange des choses qui attendent une décision
const enAttente = ref<Record<string, number>>({})
async function compter() {
  if (!compte.value?.est_administrateur) return
  const [accords, propositions, contestations, problemes, signalements, suspensions] = await Promise.all([
    appelerServeur<unknown[]>('/api/admin/accords'),
    appelerServeur<unknown[]>('/api/admin/propositions'),
    appelerServeur<unknown[]>('/api/admin/contestations'),
    appelerServeur<unknown[]>('/api/admin/devis-problemes'),
    appelerServeur<unknown[]>('/api/admin/signalements'),
    appelerServeur<unknown[]>('/api/admin/suspensions'),
  ])
  enAttente.value = {
    accords: accords.length, propositions: propositions.length, absences: contestations.length,
    devis: problemes.length, signalements: signalements.length, suspensions: suspensions.length,
  }
}
onMounted(compter)
watch(compte, compter)
// Le compteur d'une partie = la somme de ses onglets
const total = (p: (typeof parties)[number]) => p.onglets.reduce((n, o) => n + (enAttente.value[o.id] ?? 0), 0)
</script>

<template>
  <AppCarte
    v-if="chargementFait && !compte?.est_administrateur"
    titre="Réservé aux administrateurs"
    intro="Cette page n'est accessible qu'aux administrateurs de rafals."
  >
    <AppBouton pleine-largeur @click="routeur.push('/')">Retour à l'accueil</AppBouton>
  </AppCarte>

  <div v-else-if="compte" class="flex flex-col gap-5">
    <h1 class="text-[28px] font-bold">Administration</h1>

    <nav class="admin-parties" aria-label="Parties de l'administration">
      <button v-for="p in parties" :key="p.id" type="button" :aria-current="p.id === partie.id ? 'page' : undefined" @click="aller(p.onglets[0].id)">
        {{ p.texte }}<span v-if="total(p)" class="badge">{{ total(p) }}</span>
      </button>
    </nav>
    <AppOnglets v-if="partie.onglets.length > 1" :key="partie.id" v-model="ongletActif" :onglets="partie.onglets" :compteurs="enAttente" adresse-complete />

    <component :is="onglet.composant" :key="onglet.id" @maj="compter" @aller="aller" />
  </div>
</template>

<style scoped>
.admin-parties {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}
.admin-parties button {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  min-height: 42px;
  padding: 0 16px;
  border: 1px solid var(--bord);
  border-radius: 999px;
  background: var(--surface);
  font-weight: 700;
  color: var(--texte);
  cursor: pointer;
}
.admin-parties button[aria-current] {
  border-color: var(--primaire);
  background: var(--primaire-doux);
  color: var(--primaire);
}
</style>
