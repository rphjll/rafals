<script setup lang="ts">
// Mon agenda › Calendrier › [Réglages] (.doc/ihm/RM-AGENDA-IHM.md) : les mêmes réglages pour tous les métiers.
// Refaite le 08/12/2026 (Raphael : « remet les 5 mais faut que ça soit facilement accessible, bien présenté, très
// compréhensible […] un peu comme les paramètres ») : une ligne courte par réglage, avec un exemple qui change selon le choix.
// - « Réservations » : ⚡ Immédiat / Sur demande (prémium, RM-PAIEMENTS N15), au plus tôt, au plus tard, annulation gratuite ;
// - « Mon temps » : heures de début proposées, pause entre deux rendez-vous, et (plusieurs métiers) un rendez-vous bloque
//   les autres métiers. Ces 5 réglages, cachés le 15/11/2026 quand le client ne réservait plus lui-même, servent de nouveau
//   depuis la réservation directe du 26/11/2026 (calcul des créneaux libres, services/agenda.py horaires_libres).
// Réglages conseillés selon le métier (Raphael, 08/12/2026 : « pour un coiffeur ce serait pas 1 h, plutôt 15 min ») :
// encadré en haut avec [Les reprendre], et « Conseillé : … » sous chaque réglage qui s'en écarte.
import { computed, ref, watch } from 'vue'
import { appelerServeur, messageErreur } from '../../api'
import { useCompte } from '../../composables/useCompte'
import { useFormule } from '../../composables/useFormule'
import { useMessage } from '../../composables/useMessage'
import { type AgendaVisible, DELAIS_MAX, type ReglagesConseilles, DELAIS_MIN, PAUSES, dureeLisible, minutesLisibles } from '../../outils/agenda'
import { ADRESSE_FORMULE } from '../../outils/prestataires'
import { DELAIS_ANNULATION, type ReglagesReservation } from '../../outils/rendez_vous'
import AppAlerte from '../ui/AppAlerte.vue'
import AppBouton from '../ui/AppBouton.vue'
import AppFenetre from '../ui/AppFenetre.vue'
import AppIcone from '../ui/AppIcone.vue'
import AppInterrupteur from '../ui/AppInterrupteur.vue'
import AppSegment from '../ui/AppSegment.vue'
import AppSelection from '../ui/AppSelection.vue'

const props = defineProps<{ ouverte: boolean; agenda: AgendaVisible; plusieursMetiers: boolean }>()
const emit = defineEmits<{ maj: [agenda: AgendaVisible]; fermer: [] }>()
const { afficherMessage } = useMessage()
const { compte } = useCompte()
const { premium, premiumFerme, chargerFormule } = useFormule()

const immediat = ref(false) // « ⚡ Immédiat » (vrai) ou « Sur demande » (faux) pour les réservations directes
const delaiAnnulation = ref<number | null>(24)
const pas = ref(15)
const pause = ref<number | null>(0)
const auPlusTot = ref<number | null>(120)
const auPlusTard = ref<number | null>(2)
const bloqueAutres = ref(true)
const conseil = ref<ReglagesConseilles | null>(null)
const erreur = ref('')
const envoiEnCours = ref(false)

// À chaque ouverture : les valeurs enregistrées
watch(
  () => props.ouverte,
  async (ouverte) => {
    if (!ouverte) return
    erreur.value = ''
    const r = props.agenda.reglages
    pas.value = r.pas_minutes
    pause.value = r.pause_minutes
    auPlusTot.value = r.delai_min_minutes
    auPlusTard.value = r.delai_max_mois
    bloqueAutres.value = r.rendez_vous_bloque_autres_metiers
    try {
      const [reservations, conseille] = await Promise.all([
        appelerServeur<ReglagesReservation>('/api/moi/prestataire/rendez-vous/reglages'),
        appelerServeur<ReglagesConseilles>('/api/moi/agenda/reglages-conseilles'),
      ])
      conseil.value = conseille
      await chargerFormule(compte.value?.prestataire_id ?? null)
      // En gratuit, ⚡ ne s'applique pas : on montre ce que voient les clients (« Sur demande »)
      immediat.value = reservations.confirmation_automatique && premium.value
      delaiAnnulation.value = reservations.annulation_delai_heures
    } catch (e) {
      erreur.value = messageErreur(e)
    }
  },
  { immediate: true },
)

// ---------- Les choix ----------
const OPTIONS_IMMEDIAT = computed(() => [
  { valeur: 'oui' as const, texte: 'Immédiat' },
  { valeur: 'non' as const, texte: 'Sur demande' },
])
const choixImmediat = computed({
  get: () => (immediat.value ? 'oui' : 'non'),
  set: (v: 'oui' | 'non') => {
    if (v === 'oui' && !premium.value) {
      erreur.value = 'La réservation immédiate fait partie de rafals prémium.'
      return
    }
    immediat.value = v === 'oui'
  },
})
const OPTIONS_PAS = [15, 30, 60].map((m) => ({ valeur: m, texte: m === 60 ? '1 h' : `${m} min` }))
const OPTIONS_PAUSE = PAUSES.map((m) => ({ valeur: m, texte: m ? dureeLisible(m) : 'Aucune' }))
const OPTIONS_TOT = DELAIS_MIN.map((m) => ({ valeur: m, texte: m ? `${dureeLisible(m)} avant` : 'Sans délai' }))
const OPTIONS_TARD = DELAIS_MAX.map((n) => ({ valeur: n, texte: n === 12 ? '1 an' : `${n} mois` }))
const OPTIONS_ANNULATION = DELAIS_ANNULATION.map((h) => ({ valeur: h, texte: `${h} h avant` }))

// ---------- Les réglages conseillés pour son métier ----------
/** Le texte du choix conseillé quand il diffère du choix actuel, sinon '' (ex. « Conseillé : 15 min ») */
function ecart(options: { valeur: number; texte: string }[], actuel: number | null, conseille: number | undefined): string {
  if (conseille === undefined || actuel === conseille) return ''
  return `Conseillé : ${options.find((o) => o.valeur === conseille)?.texte ?? conseille}`
}
const ecarts = computed(() => {
  const c = conseil.value
  return {
    pas: ecart(OPTIONS_PAS, pas.value, c?.pas_minutes),
    pause: ecart(OPTIONS_PAUSE, pause.value, c?.pause_minutes),
    tot: ecart(OPTIONS_TOT, auPlusTot.value, c?.delai_min_minutes),
    tard: ecart(OPTIONS_TARD, auPlusTard.value, c?.delai_max_mois),
    annulation: ecart(OPTIONS_ANNULATION, delaiAnnulation.value, c?.annulation_delai_heures),
  }
})
const suitLeConseil = computed(() => Object.values(ecarts.value).every((texte) => !texte))

/** Remet les 5 réglages conseillés dans la fenêtre (enregistrés seulement avec [Enregistrer]) */
function reprendreConseil() {
  const c = conseil.value
  if (!c) return
  pas.value = c.pas_minutes
  pause.value = c.pause_minutes
  auPlusTot.value = c.delai_min_minutes
  auPlusTard.value = c.delai_max_mois
  delaiAnnulation.value = c.annulation_delai_heures
}

// ---------- Les exemples, qui suivent le choix ----------
const exempleImmediat = computed(() =>
  immediat.value ? 'Le rendez-vous est confirmé tout de suite.' : 'Vous acceptez chaque réservation (24 h pour répondre).',
)
const exempleTot = computed(() => {
  const d = auPlusTot.value ?? 0
  if (!d) return 'Un client peut réserver pour tout de suite.'
  if (d < 1440) return `S'il est 14 h, la première heure proposée est ${minutesLisibles(14 * 60 + d)}.`
  return `Pas de rendez-vous avant ${dureeLisible(d)}.`
})
const exempleTard = computed(() => {
  const limite = new Date()
  limite.setMonth(limite.getMonth() + (auPlusTard.value ?? 2))
  return `Aujourd'hui, rien après le ${limite.toLocaleDateString('fr-FR', { day: '2-digit', month: '2-digit', year: 'numeric' })}.`
})
const exempleAnnulation = computed(() => {
  const textes: Record<number, string> = { 2: 'samedi 13 h', 12: 'samedi 3 h', 24: 'vendredi 15 h', 48: 'jeudi 15 h' }
  return `Rendez-vous samedi à 15 h : annulation sans frais jusqu'à ${textes[delaiAnnulation.value ?? 24] ?? ''}.`
})
const exemplePas = computed(() => [0, 1, 2].map((i) => minutesLisibles(9 * 60 + i * pas.value)).join(', ') + '…')
const exemplePause = computed(() => {
  const p = pause.value ?? 0
  return p ? `Fini à 10 h : le suivant à ${minutesLisibles(10 * 60 + p)} au plus tôt.` : 'Fini à 10 h : le suivant peut commencer à 10 h.'
})
const exempleAutres = computed(() =>
  bloqueAutres.value ? 'Un rendez-vous à 10 h bloque 10 h dans tous vos métiers.' : 'Chaque métier a son propre calendrier.',
)

async function enregistrer() {
  erreur.value = ''
  envoiEnCours.value = true
  try {
    await appelerServeur('/api/moi/prestataire/rendez-vous/reglages', {
      // Prémium fermé : la ligne est cachée, on n'envoie rien (le choix enregistré est gardé pour l'ouverture)
      ...(premiumFerme.value ? {} : { confirmation_automatique: immediat.value }),
      annulation_delai_heures: delaiAnnulation.value,
    })
    const agenda = await appelerServeur<AgendaVisible>('/api/moi/agenda/reglages', {
      pas_minutes: pas.value,
      pause_minutes: pause.value ?? 0,
      delai_min_minutes: auPlusTot.value ?? 0,
      delai_max_mois: auPlusTard.value ?? 2,
      rendez_vous_bloque_autres_metiers: bloqueAutres.value,
    })
    emit('maj', { ...props.agenda, reglages: agenda.reglages })
    emit('fermer')
    afficherMessage('Réglages enregistrés.')
  } catch (e) {
    erreur.value = messageErreur(e)
  } finally {
    envoiEnCours.value = false
  }
}
</script>

<template>
  <AppFenetre :ouverte="ouverte" titre="Réglages de mon agenda" large @fermer="emit('fermer')">
    <div class="flex flex-col gap-5 text-texte">
      <p class="doux petit">Ils valent pour tous vos métiers. Les clients ne voient que les créneaux qui les respectent.</p>

      <div v-if="conseil" class="carte conseil-metier">
        <span class="ico-rond"><AppIcone nom="ok" /></span>
        <div class="flex-1 min-w-0">
          <b>Réglages conseillés pour : {{ conseil.metier }}</b>
          <span class="doux">{{ suitLeConseil ? 'Vous les suivez.' : 'Choisis pour votre métier. Vous pouvez les changer.' }}</span>
        </div>
        <AppBouton v-if="!suitLeConseil" variante="secondaire" petit @click="reprendreConseil">Les reprendre</AppBouton>
      </div>

      <section>
        <h3 class="titre-partie">Réservations</h3>
        <div class="carte py-1 px-[18px]">
          <div v-if="!premiumFerme" class="ligne-reglage">
            <span class="ico-rond"><AppIcone nom="ok" /></span>
            <div class="txt">
              <b>Quand un client réserve
                <RouterLink v-if="!premium" :to="ADRESSE_FORMULE" class="puce p-neutre ml-1"><AppIcone nom="cadenas" class="size-3.5" />Prémium</RouterLink></b>
              <span>{{ exempleImmediat }}</span>
            </div>
            <div class="ctrl"><AppSegment v-model="choixImmediat" etiquette="Quand un client réserve" :options="OPTIONS_IMMEDIAT" en-ligne /></div>
          </div>
          <div class="ligne-reglage">
            <span class="ico-rond"><AppIcone nom="horloge" /></span>
            <div class="txt"><b>Réserver au plus tôt</b><span>{{ exempleTot }}</span><span v-if="ecarts.tot" class="conseille">{{ ecarts.tot }}</span></div>
            <div class="ctrl"><AppSelection v-model="auPlusTot" etiquette="Réserver au plus tôt" cachee :options="OPTIONS_TOT" /></div>
          </div>
          <div class="ligne-reglage">
            <span class="ico-rond"><AppIcone nom="agenda" /></span>
            <div class="txt"><b>Réserver au plus tard</b><span>{{ exempleTard }}</span><span v-if="ecarts.tard" class="conseille">{{ ecarts.tard }}</span></div>
            <div class="ctrl"><AppSelection v-model="auPlusTard" etiquette="Réserver au plus tard" cachee :options="OPTIONS_TARD" /></div>
          </div>
          <div class="ligne-reglage">
            <span class="ico-rond"><AppIcone nom="retour" /></span>
            <div class="txt"><b>Annulation gratuite</b><span>{{ exempleAnnulation }}</span><span v-if="ecarts.annulation" class="conseille">{{ ecarts.annulation }}</span></div>
            <div class="ctrl"><AppSelection v-model="delaiAnnulation" etiquette="Annulation gratuite" cachee :options="OPTIONS_ANNULATION" /></div>
          </div>
        </div>
      </section>

      <section>
        <h3 class="titre-partie">Mon temps</h3>
        <div class="carte py-1 px-[18px]">
          <div class="ligne-reglage">
            <span class="ico-rond"><AppIcone nom="horloge" /></span>
            <div class="txt"><b>Heures de début proposées</b><span>{{ exemplePas }}</span><span v-if="ecarts.pas" class="conseille">{{ ecarts.pas }}</span></div>
            <div class="ctrl"><AppSegment v-model="pas" etiquette="Heures de début proposées" :options="OPTIONS_PAS" en-ligne /></div>
          </div>
          <div class="ligne-reglage">
            <span class="ico-rond"><AppIcone nom="horloge" /></span>
            <div class="txt"><b>Pause entre deux rendez-vous</b><span>{{ exemplePause }}</span><span v-if="ecarts.pause" class="conseille">{{ ecarts.pause }}</span></div>
            <div class="ctrl"><AppSelection v-model="pause" etiquette="Pause entre deux rendez-vous" cachee :options="OPTIONS_PAUSE" /></div>
          </div>
          <div v-if="plusieursMetiers" class="ligne-reglage">
            <span class="ico-rond"><AppIcone nom="outils" /></span>
            <div class="txt"><b>Un rendez-vous bloque mes autres métiers</b><span>{{ exempleAutres }}</span></div>
            <div class="ctrl"><AppInterrupteur v-model="bloqueAutres" etiquette="Un rendez-vous bloque mes autres métiers" /></div>
          </div>
        </div>
      </section>

      <AppAlerte v-if="erreur">{{ erreur }}</AppAlerte>
    </div>
    <template #pied>
      <AppBouton :occupe="envoiEnCours" @click="enregistrer">Enregistrer</AppBouton>
      <AppBouton variante="secondaire" @click="emit('fermer')">Annuler</AppBouton>
    </template>
  </AppFenetre>
</template>

<style scoped>
.titre-partie {
  margin-bottom: 8px;
  font-size: 13px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: var(--texte-doux);
}
.ligne-reglage {
  flex-wrap: wrap;
}
.conseil-metier {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 14px 18px;
  flex-wrap: wrap;
}
.conseil-metier b,
.conseil-metier .doux {
  display: block;
  font-size: 14px;
}
.txt .conseille {
  color: var(--primaire);
  font-size: 13px;
  font-weight: 600;
}
.ctrl {
  flex: none;
  min-width: 150px;
  display: flex;
  justify-content: flex-end;
}
@media (max-width: 560px) {
  .ctrl {
    width: 100%;
    justify-content: flex-start;
  }
}
</style>
