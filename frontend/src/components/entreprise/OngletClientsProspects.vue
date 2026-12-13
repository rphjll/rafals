<script setup lang="ts">
// « Mon entreprise » › « Clients » (lot 20.2) : en UNE liste, sans doublon, les clients rafals (ceux de « Mes clients »)
// et les prospects ajoutés à la main. Pastilles d'état, recherche, filtre par état ; un clic ouvre la ligne :
// coordonnées, historique des échanges (notes datées). Règles : RM-ENTREPRISE-PROSPECTS.md ; fiche : RM-MON-ENTREPRISE-IHM.md
import { computed, onMounted, ref } from 'vue'
import { appelerServeur, messageErreur } from '../../api'
import { useMessage } from '../../composables/useMessage'
import { formaterDate } from '../../outils/dates'
import {
  ADRESSE_PROSPECTS, ETATS, FILTRES, type Filtre, type Personne, correspond, origine,
} from '../../outils/entreprise_prospects'
import AppAlerte from '../ui/AppAlerte.vue'
import AppBadge from '../ui/AppBadge.vue'
import AppBouton from '../ui/AppBouton.vue'
import AppFenetre from '../ui/AppFenetre.vue'
import AppIcone from '../ui/AppIcone.vue'
import AppInitiales from '../ui/AppInitiales.vue'
import AppSquelette from '../ui/AppSquelette.vue'
import ClientsEvolution from './ClientsEvolution.vue'
import ProspectFenetre from './ProspectFenetre.vue'
import ProspectHistorique from './ProspectHistorique.vue'

const PAR_PAGE = 30

const { afficherMessage } = useMessage()
const personnes = ref<Personne[] | null>(null)
const erreur = ref('')
const recherche = ref('')
const filtre = ref<Filtre>('tous')
const nombreAffiches = ref(PAR_PAGE)
const ouverte = ref<string | null>(null)

// Fenêtres : ajout / modification, et confirmation de la suppression
const fenetre = ref(false)
const aModifier = ref<Personne | null>(null)
const aSupprimer = ref<Personne | null>(null)
const erreurSuppression = ref('')
const suppressionEnCours = ref(false)

async function lire() {
  try {
    personnes.value = await appelerServeur<Personne[]>(ADRESSE_PROSPECTS)
    erreur.value = ''
  } catch (e) {
    erreur.value = messageErreur(e)
  }
}
onMounted(lire)

/** Le nombre de chaque pastille du filtre. Ex. « À contacter 3 » */
const compte = computed(() => {
  const nombres: Record<Filtre, number> = { tous: 0, a_contacter: 0, en_discussion: 0, devenu_client: 0, perdu: 0 }
  for (const p of personnes.value ?? []) {
    nombres.tous++
    nombres[p.etat]++
  }
  return nombres
})

const trouvees = computed(() =>
  (personnes.value ?? []).filter((p) => (filtre.value === 'tous' || p.etat === filtre.value) && correspond(p, recherche.value)),
)

function choisirFiltre(valeur: Filtre) {
  filtre.value = valeur
  nombreAffiches.value = PAR_PAGE
}

function basculer(personne: Personne) {
  ouverte.value = ouverte.value === personne.cle ? null : personne.cle
}

function ajouter() {
  aModifier.value = null
  fenetre.value = true
}

function modifier(personne: Personne) {
  aModifier.value = personne
  fenetre.value = true
}

async function enregistre() {
  fenetre.value = false
  await lire()
}

function demanderSuppression(personne: Personne) {
  erreurSuppression.value = ''
  aSupprimer.value = personne
}

async function supprimer() {
  const personne = aSupprimer.value
  if (!personne?.prospect_id) return
  suppressionEnCours.value = true
  erreurSuppression.value = ''
  try {
    await appelerServeur(`${ADRESSE_PROSPECTS}/${personne.prospect_id}/supprimer`, {})
    afficherMessage(`${personne.nom} : supprimé`)
    aSupprimer.value = null
    if (ouverte.value === personne.cle) ouverte.value = null
    await lire()
  } catch (e) {
    erreurSuppression.value = messageErreur(e)
  } finally {
    suppressionEnCours.value = false
  }
}

/** La 2e ligne de la carte. Ex. « Pessac · voisin de Mme Petit » ou « Client rafals · 2 rendez-vous » */
function detail(personne: Personne): string {
  return [personne.ville, origine(personne)].filter(Boolean).join(' · ')
}
</script>

<template>
  <section class="section">
    <div class="section-titre tete-clients">
      <div>
        <h2>Clients et prospects</h2>
        <p class="doux petit">Vos clients rafals et les personnes que vous voulez démarcher.</p>
      </div>
      <AppBouton v-if="!erreur" @click="ajouter"><AppIcone nom="plus" />Ajouter un prospect</AppBouton>
    </div>

    <ClientsEvolution />

    <AppAlerte v-if="erreur">{{ erreur }}</AppAlerte>
    <AppSquelette v-else-if="personnes === null" forme="ligne" :nombre="4" etiquette="Chargement de vos clients" />

    <div v-else-if="!personnes.length" class="carte vide">
      <h3>Pas encore de client ni de prospect</h3>
      <p style="margin-top: 6px">Vos clients rafals arrivent ici tout seuls après un rendez-vous ou un devis. Ajoutez aussi les personnes rencontrées ailleurs.</p>
      <div class="btns" style="justify-content: center; margin-top: 14px">
        <AppBouton @click="ajouter"><AppIcone nom="plus" />Ajouter un prospect</AppBouton>
      </div>
    </div>

    <template v-else>
      <!-- Filtre par état (pastilles avec leur nombre) et recherche -->
      <div class="chips" role="group" aria-label="Filtrer par état">
        <button
          v-for="f in FILTRES" :key="f.valeur" type="button" class="chip" :class="{ on: filtre === f.valeur }"
          :aria-pressed="filtre === f.valeur" @click="choisirFiltre(f.valeur)"
        >{{ f.texte }} <span class="nb">{{ compte[f.valeur] }}</span></button>
      </div>
      <div class="champ cherche">
        <label for="chercher-prospect" class="sr-only">Chercher un client ou un prospect</label>
        <input id="chercher-prospect" v-model="recherche" type="search" placeholder="Chercher un nom, une ville, un numéro…" autocomplete="off" @input="nombreAffiches = PAR_PAGE" />
      </div>

      <div v-if="trouvees.length" class="liste">
        <div v-for="personne in trouvees.slice(0, nombreAffiches)" :key="personne.cle" class="dep" :class="{ ouvert: ouverte === personne.cle }">
          <button type="button" class="dep-tete" :aria-expanded="ouverte === personne.cle" :aria-controls="`fiche-${personne.cle}`" @click="basculer(personne)">
            <AppInitiales :nom="personne.nom" />
            <span class="txt">
              <b class="nom">{{ personne.nom }}<span v-if="personne.client_id !== null" class="rafals" title="Client rafals">rafals</span></b>
              <span>{{ detail(personne) }}</span>
              <span v-if="personne.derniere_note" class="note">« {{ personne.derniere_note }} » · {{ formaterDate(personne.derniere_note_le!) }}</span>
            </span>
            <span class="fin">
              <AppBadge :etat="ETATS[personne.etat].badge">{{ ETATS[personne.etat].texte }}</AppBadge>
              <span class="chev" aria-hidden="true">›</span>
            </span>
          </button>
          <div v-if="ouverte === personne.cle" :id="`fiche-${personne.cle}`" class="dep-corps">
            <ProspectHistorique :personne="personne" @modifier="modifier(personne)" @supprimer="demanderSuppression(personne)" @change="lire" />
          </div>
        </div>
      </div>
      <p v-else class="carte vide">
        Personne ne correspond<template v-if="recherche.trim()"> à « {{ recherche.trim() }} »</template><template v-if="filtre !== 'tous'"> dans « {{ FILTRES.find((f) => f.valeur === filtre)?.texte }} »</template>.
      </p>
      <div v-if="trouvees.length > nombreAffiches">
        <AppBouton variante="secondaire" @click="nombreAffiches += PAR_PAGE">Voir les {{ Math.min(PAR_PAGE, trouvees.length - nombreAffiches) }} suivants</AppBouton>
      </div>
    </template>

    <ProspectFenetre :ouverte="fenetre" :personne="aModifier" @fermer="fenetre = false" @enregistre="enregistre" />

    <AppFenetre :ouverte="aSupprimer !== null" :titre="`Supprimer ${aSupprimer?.nom ?? ''} ?`" @fermer="aSupprimer = null">
      <p v-if="aSupprimer && aSupprimer.client_id !== null">Les informations ajoutées à la main, et les notes prises avant qu'elle devienne cliente sur rafals, seront effacées. Cette personne reste dans la liste comme client rafals, avec ses autres notes.</p>
      <p v-else-if="aSupprimer?.notes">Sa fiche et ses {{ aSupprimer.notes }} note{{ aSupprimer.notes > 1 ? 's' : '' }} d'échange seront effacées pour de bon.</p>
      <p v-else>Sa fiche sera effacée pour de bon.</p>
      <AppAlerte v-if="erreurSuppression">{{ erreurSuppression }}</AppAlerte>
      <template #pied>
        <AppBouton variante="danger" :occupe="suppressionEnCours" @click="supprimer">Supprimer {{ aSupprimer?.nom }}</AppBouton>
        <AppBouton variante="secondaire" @click="aSupprimer = null">Garder</AppBouton>
      </template>
    </AppFenetre>
  </section>
</template>

<style scoped>
.tete-clients > div {
  min-width: 0;
}
.tete-clients {
  flex-wrap: wrap;
  align-items: flex-start;
}
.tete-clients h2 {
  font-family: var(--police-titre);
  font-size: 22px;
  font-weight: 800;
}
.tete-clients :deep(.i) {
  width: 18px;
  height: 18px;
}
.chip .nb {
  margin-left: 4px;
  opacity: 0.7;
  font-variant-numeric: tabular-nums;
}
.cherche input {
  width: 100%;
}
.dep-tete {
  align-items: flex-start;
}
.dep-tete :deep(.av) {
  margin-top: 2px;
}
.nom {
  display: flex !important;
  align-items: center;
  gap: 8px;
}
.rafals {
  font-family: var(--police-marque, inherit);
  font-size: 11px;
  font-weight: 800;
  padding: 1px 7px;
  border-radius: 999px;
  background: var(--primaire-doux);
  color: var(--primaire);
}
.note {
  font-style: italic;
}
.fin {
  flex: none;
  display: flex;
  align-items: center;
  gap: 8px;
  align-self: center;
}
@media (max-width: 560px) {
  .dep-tete {
    flex-wrap: wrap;
  }
  .dep-tete .txt {
    flex: 1 1 calc(100% - 70px);
  }
  .fin {
    width: 100%;
    justify-content: space-between;
  }
}
</style>
