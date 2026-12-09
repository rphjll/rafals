<script setup lang="ts">
// « Paramètres » (.doc/ihm/RM-PARAMETRES-IHM.md), ouverte depuis la liste sous le prénom (demande de Raphael du 17/10/2026).
// Simplifiée le 08/12/2026 (Raphael : « trop de trucs dans tous les sens ») : menu à gauche, une partie à la fois,
// une ligne courte par réglage (maquette .doc/ihm/maquette-parametres-simple.html).
// - « Mon compte » : e-mail, mot de passe, adresse de secours, code sur un nouvel appareil (lots 19.8 et 19.9).
// - « Notifications » : nouvelles demandes (prestataire seulement), puis les prestataires suivis.
// - « Ma formule » (prestataire seulement, 08/12/2026) : rafals gratuit ou prémium (RM-PAIEMENTS N15).
// - « Mes coordonnées » (prestataire seulement, lot 19.15) : téléphone et e-mail affichés ou non sur sa page publique.
// - « Apparence » : thème Automatique, Clair ou Sombre, gardé dans l'appareil. Seule partie sans être connecté.
import { computed, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import ReglagesAbonnements from '../components/abonnements/ReglagesAbonnements.vue'
import ReglagesAlertes from '../components/alertes/ReglagesAlertes.vue'
import ReglagesSecurite from '../components/compte/ReglagesSecurite.vue'
import ReglagesFormule from '../components/formule/ReglagesFormule.vue'
import ReglagesAgences from '../components/prestataire/ReglagesAgences.vue'
import ReglagesCoordonnees from '../components/prestataire/ReglagesCoordonnees.vue'
import AppOnglets from '../components/ui/AppOnglets.vue'
import AppSegment from '../components/ui/AppSegment.vue'
import { useCompte } from '../composables/useCompte'
import { useMessage } from '../composables/useMessage'
import { useTheme, type ChoixTheme } from '../composables/useTheme'
import type { NomIcone } from '../outils/icones'

const { choix, choisirTheme } = useTheme()
const { afficherMessage } = useMessage()
const { compte } = useCompte()
const route = useRoute()
const routeur = useRouter()

const PARTIES: { id: string; texte: string; picto: NomIcone; connecte: boolean; prestataire?: boolean }[] = [
  { id: 'compte', texte: 'Mon compte', picto: 'moi', connecte: true },
  { id: 'notifications', texte: 'Notifications', picto: 'cloche', connecte: true },
  { id: 'formule', texte: 'Ma formule', picto: 'fusee', connecte: true, prestataire: true },
  { id: 'coordonnees', texte: 'Mes coordonnées', picto: 'telephone', connecte: true, prestataire: true },
  // Lot 19.18 : agences du responsable, et invitations reçues par un employé (pour tout compte connecté)
  { id: 'agences', texte: 'Mes agences', picto: 'batiment', connecte: true },
  { id: 'apparence', texte: 'Apparence', picto: 'reglages', connecte: false },
]
const onglets = computed(() =>
  PARTIES.filter((p) => (!p.connecte || compte.value) && (!p.prestataire || compte.value?.prestataire_id)),
)
const onglet = ref('')

// Anciennes adresses à ancre (ex. /parametres#abonnements dans un vieux lien) : ouvrent la bonne partie
const ANCRES: Record<string, string> = { '#securite': 'compte', '#abonnements': 'notifications', '#notifications': 'notifications' }
watch(
  () => route.hash,
  (ancre) => {
    const id = ANCRES[ancre]
    if (id) routeur.replace({ query: id === onglets.value[0]?.id ? {} : { onglet: id } })
  },
  { immediate: true },
)

const options: { valeur: ChoixTheme; texte: string; exemple: string }[] = [
  { valeur: 'auto', texte: 'Automatique', exemple: 'Comme votre téléphone ou votre ordinateur. Gardé sur cet appareil.' },
  { valeur: 'clair', texte: 'Clair', exemple: 'Toujours clair. Gardé sur cet appareil.' },
  { valeur: 'sombre', texte: 'Sombre', exemple: 'Toujours sombre, plus doux le soir. Gardé sur cet appareil.' },
]
const messages: Record<ChoixTheme, string> = {
  auto: 'Thème automatique : comme votre appareil.',
  clair: 'Thème clair activé.',
  sombre: 'Thème sombre activé.',
}

// Effet immédiat, sans bouton « Enregistrer »
function changer(nouveau: ChoixTheme) {
  choisirTheme(nouveau)
  afficherMessage(messages[nouveau])
}
</script>

<template>
  <div class="page">
    <div class="tete"><h1>Paramètres</h1></div>
    <div :class="onglets.length > 1 ? 'cadre-cote' : ''">
      <AppOnglets v-if="onglets.length > 1" v-model="onglet" :onglets="onglets" cote />
      <div class="min-w-0">
        <ReglagesSecurite v-if="onglet === 'compte'" />
        <ReglagesFormule v-else-if="onglet === 'formule'" />
        <ReglagesCoordonnees v-else-if="onglet === 'coordonnees'" />
        <ReglagesAgences v-else-if="onglet === 'agences'" />
        <div v-else-if="onglet === 'notifications'" class="flex flex-col gap-6">
          <ReglagesAlertes v-if="compte?.prestataire_id" />
          <ReglagesAbonnements />
        </div>
        <section v-else class="section">
          <div class="carte p-[18px]">
            <div class="reglage">
              <b>Thème</b>
              <AppSegment :model-value="choix" etiquette="Thème" :options="options" @update:model-value="changer" />
              <p class="doux petit">{{ options.find((o) => o.valeur === choix)?.exemple }}</p>
            </div>
          </div>
        </section>
      </div>
    </div>
  </div>
</template>
