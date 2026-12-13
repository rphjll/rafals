<script setup lang="ts">
// Mon profil › Mes réductions (lot 18.4, 11/12/2026 ; RM-PROMOTIONS.md § 3 ; .doc/ihm/RM-PROFIL-IHM.md).
// Une réduction par métier : pourcentage ou montant, date de fin obligatoire, pour tous les clients à chaque réservation
// (Raphael, 11/12/2026 : « doit y avoir toujours la réduction »). Ex. « Coiffeur · −20 % · jusqu'au 31/12 · 3 réservations » [Arrêter].
import { computed, onMounted, ref } from 'vue'
import { appelerServeur, messageErreur } from '../../api'
import { useMessage } from '../../composables/useMessage'
import { aujourdhuiIso } from '../../outils/dates'
import { versCentimes } from '../../outils/prix'
import type { ProfilPrestataire } from '../../outils/prestataires'
import { type Reduction, texteUtilisations } from '../../outils/promotions'
import AppAlerte from '../ui/AppAlerte.vue'
import AppBouton from '../ui/AppBouton.vue'
import AppChamp from '../ui/AppChamp.vue'
import AppFenetre from '../ui/AppFenetre.vue'
import AppSection from '../ui/AppSection.vue'
import AppSegment from '../ui/AppSegment.vue'
import AppSelection from '../ui/AppSelection.vue'

const props = defineProps<{ profil: ProfilPrestataire }>()
const { afficherMessage } = useMessage()

const reductions = ref<Reduction[]>([])
async function charger() {
  try {
    reductions.value = await appelerServeur<Reduction[]>('/api/moi/prestataire/promotions')
  } catch {
    reductions.value = []
  }
}
onMounted(charger)

const mesMetiers = computed(() =>
  [props.profil.metier_principal, ...props.profil.metiers_secondaires].map((m) => ({ valeur: m.id, texte: m.nom })),
)

// [Ajouter une réduction] : la fenêtre
const ouverte = ref(false)
const metierId = ref<number | null>(null)
const genre = ref<'pourcentage' | 'montant'>('pourcentage')
const valeur = ref('')
const debut = ref('')
const fin = ref('')
const maximum = ref('')
const erreur = ref('')
function ouvrir(metier?: number) {
  metierId.value = metier ?? mesMetiers.value[0]?.valeur ?? null
  genre.value = 'pourcentage'
  valeur.value = ''
  debut.value = ''
  fin.value = ''
  maximum.value = ''
  erreur.value = ''
  ouverte.value = true
}
const remplace = computed(() => reductions.value.find((r) => r.metier_id === metierId.value) ?? null)

async function enregistrer() {
  erreur.value = ''
  const nombre = genre.value === 'pourcentage' ? Number(valeur.value.replace('%', '').trim()) : versCentimes(valeur.value)
  if (!metierId.value) return (erreur.value = 'Choisissez le métier.')
  if (!nombre || Number.isNaN(nombre)) return (erreur.value = genre.value === 'pourcentage' ? 'Écrivez un pourcentage, ex. 20.' : 'Écrivez un montant, ex. 10.')
  if (!fin.value) return (erreur.value = 'Choisissez la date de fin.')
  try {
    await appelerServeur('/api/moi/prestataire/promotions', {
      metier_id: metierId.value, genre: genre.value, valeur: nombre,
      debut_le: debut.value || null, fin_le: fin.value, utilisations_max: maximum.value ? Number(maximum.value) : null,
    })
    ouverte.value = false
    afficherMessage('Réduction enregistrée : vos clients la voient sur votre page et en réservant.')
    await charger()
  } catch (e) {
    erreur.value = messageErreur(e) // ex. « La réduction va de 5 % à 90 %. »
  }
}

async function arreter(r: Reduction) {
  try {
    await appelerServeur(`/api/moi/prestataire/promotions/${r.id}/arreter`, {})
    afficherMessage(`Réduction arrêtée sur ${r.metier}.`)
    await charger()
  } catch (e) {
    afficherMessage(messageErreur(e), 'erreur')
  }
}
</script>

<template>
  <AppSection titre="Mes réductions">
    <div v-if="reductions.length" class="liste">
      <div v-for="r in reductions" :key="r.id" class="ligne ligne-rdv">
        <div class="txt">
          <b>{{ r.metier }} · {{ r.texte }}</b>
          <span>{{ r.commencee ? texteUtilisations(r) : 'Pas encore commencée' }}</span>
        </div>
        <span class="fin">
          <button type="button" class="btn btn-2 btn-petit" @click="arreter(r)">Arrêter</button>
        </span>
      </div>
    </div>
    <p v-else class="doux petit">Offrez une réduction sur un métier, par exemple −20 % jusqu’au 31 décembre, ou −10 € par réservation.</p>
    <div><AppBouton variante="secondaire" @click="ouvrir()">Ajouter une réduction</AppBouton></div>
  </AppSection>

  <AppFenetre :ouverte="ouverte" titre="Ajouter une réduction" @fermer="ouverte = false">
    <AppSelection v-model="metierId" etiquette="Sur quel métier ?" :options="mesMetiers" obligatoire />
    <AppSegment
      v-model="genre"
      etiquette="Sorte de réduction"
      :options="[{ valeur: 'pourcentage', texte: 'Pourcentage (%)' }, { valeur: 'montant', texte: 'Montant (€)' }]"
      en-ligne
    />
    <AppChamp
      v-model="valeur"
      :etiquette="genre === 'pourcentage' ? 'Réduction (%)' : 'Réduction (€)'"
      inputmode="decimal"
      :placeholder="genre === 'pourcentage' ? 'Ex. 20' : 'Ex. 10'"
      :aide="genre === 'pourcentage' ? 'De 5 % à 90 %.' : 'De 1 € à 1 000 €, retirés du prix de la réservation.'"
      obligatoire
    />
    <AppChamp v-model="debut" etiquette="À partir du (facultatif)" type="date" :min="aujourdhuiIso()" aide="Vide : dès maintenant." />
    <AppChamp v-model="fin" etiquette="Jusqu’au" type="date" :min="aujourdhuiIso()" obligatoire />
    <AppChamp v-model="maximum" etiquette="Nombre de réservations au plus (facultatif)" inputmode="numeric" placeholder="Ex. 20" aide="Vide : pas de limite." />
    <p class="doux petit">C’est vous qui offrez la réduction : le client paie moins, vous recevez le prix réduit.</p>
    <AppAlerte v-if="remplace" etat="neutre">Elle remplacera votre réduction actuelle sur ce métier ({{ remplace.texte }}).</AppAlerte>
    <AppAlerte v-if="erreur">{{ erreur }}</AppAlerte>
    <template #pied>
      <AppBouton @click="enregistrer">Enregistrer</AppBouton>
      <AppBouton variante="secondaire" @click="ouverte = false">Annuler</AppBouton>
    </template>
  </AppFenetre>
</template>
