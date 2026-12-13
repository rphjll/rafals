<script setup lang="ts">
// Onglet « Demandes » (lot 14.2 ; .doc/ihm/RM-DEMANDES-IHM.md), identique à la grande maquette depuis le 10/11/2026 :
// le titre et [+ Publier une demande], puis 2 sous-onglets.
// « Toutes les demandes » : les demandes des autres, lues par tous, avec [Faire une proposition] ou 🔒 et sa raison.
// Prestataire sans aucune demande publiée : pas de sous-onglets (25/11/2026).
// « Mes demandes » : les miennes, « En cours » puis « Terminées », repliées en une ligne ; un clic ouvre le détail.
import AppSquelette from '../components/ui/AppSquelette.vue'
import { computed, onMounted, ref } from 'vue'
import { versConnexion } from '../composables/useConnexionRequise'
import AppVide from '../components/ui/AppVide.vue'
import { appelerServeur, messageErreur } from '../api'
import CarteDemande from '../components/demandes/CarteDemande.vue'
import ListeMesDemandes from '../components/demandes/ListeMesDemandes.vue'
import AppAlerte from '../components/ui/AppAlerte.vue'
import AppIcone from '../components/ui/AppIcone.vue'
import AppOnglets from '../components/ui/AppOnglets.vue'
import { useCompte } from '../composables/useCompte'
import type { DemandeVisible } from '../outils/demandes'

const { compte, chargementFait } = useCompte()
const onglet = ref('pres')
const nombreMiennes = ref<number | null>(null) // toutes, même terminées : décide si les sous-onglets sont montrés
const nombreEnCours = ref(0) // l'onglet ne compte que celles en cours (12/12/2026)
const onglets = computed(() => [
  { id: 'pres', texte: 'Toutes les demandes' },
  { id: 'miennes', texte: nombreEnCours.value ? `Mes demandes (${nombreEnCours.value})` : 'Mes demandes' },
])

const toutes = ref<DemandeVisible[] | null>(null)
const erreur = ref('')
// Ma propre demande n'est que dans « Mes demandes » (demande de Raphael du 09/11/2026, sur la maquette)
const autres = computed(() => (toutes.value ?? []).filter((d) => !d.a_moi))
async function charger() {
  try {
    toutes.value = await appelerServeur<DemandeVisible[]>('/api/demandes')
  } catch (e) {
    erreur.value = messageErreur(e)
  }
}
onMounted(charger)

// Un prestataire qui n'a jamais publié de demande (sans SIRET, auto-entrepreneur ou entreprise) ne voit pas les
// sous-onglets : directement la liste (demande de Raphael du 25/11/2026). Ils reviennent dès sa première demande.
const sansOnglets = computed(() => !!compte.value?.prestataire_id && nombreMiennes.value === 0)
const vue = computed(() => (sansOnglets.value ? 'pres' : onglet.value))
</script>

<template>
  <div class="page">
    <div class="section-titre" style="align-items: center; flex-wrap: wrap">
      <div class="tete">
        <h1>Demandes</h1>
        <p>Ce que les clients cherchent en ce moment. Tout le monde peut voir ces demandes.</p>
      </div>
      <RouterLink class="btn btn-1" :to="compte ? '/demandes/nouvelle' : versConnexion('/demandes/nouvelle')"><AppIcone nom="plus" />Publier une demande</RouterLink>
    </div>
    <AppOnglets v-if="!sansOnglets" v-model="onglet" :onglets="onglets" />

    <template v-if="vue === 'pres'">
      <AppAlerte v-if="erreur">{{ erreur }}</AppAlerte>
      <template v-else-if="toutes">
        <p class="doux petit">
          <!-- Lot 19.1 : pour un prestataire, la liste est classée pour lui par le serveur (services/classement_demandes.py) -->
          <template v-if="compte?.prestataire_id">
            {{ autres.length }} demande{{ autres.length > 1 ? 's' : '' }} en ligne. D'abord celles de vos métiers, dans votre zone : vous pouvez y répondre.
          </template>
          <template v-else>{{ autres.length }} demande{{ autres.length > 1 ? 's' : '' }} en ligne, de la plus récente à la plus ancienne.</template>
        </p>
        <CarteDemande v-for="demande in autres" :key="demande.id" :demande="demande" @maj="charger" />
        <AppVide
          v-if="!autres.length"
          titre="Aucune demande en ligne pour l’instant"
          :texte="compte?.prestataire_id ? 'Revenez bientôt.' : undefined"
          :bouton="compte?.prestataire_id ? undefined : 'Publier une demande'"
          vers="/demandes/nouvelle"
        />
      </template>
      <AppSquelette v-else forme="carte" :nombre="3" etiquette="Chargement des demandes" />
    </template>

    <template v-else>
      <template v-if="chargementFait && !compte">
        <div class="carte vide">
          <h3>Connectez-vous pour voir vos demandes</h3>
          <RouterLink class="btn btn-1" :to="versConnexion('/demandes')" style="margin-top: 14px">Se connecter</RouterLink>
        </div>
      </template>
      <p v-else class="doux petit">Ce que vous avez publié, et les réponses des prestataires.</p>
    </template>
    <!-- Toujours chargée (même cachée) pour que le nombre de l'onglet soit juste -->
    <div v-if="compte" v-show="vue === 'miennes'" class="contents">
      <ListeMesDemandes @nombre="(n, enCours) => ((nombreMiennes = n), (nombreEnCours = enCours))" />
    </div>
  </div>
</template>
