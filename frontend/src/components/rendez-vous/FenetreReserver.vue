<script setup lang="ts">
// Fenêtre [Réserver] de la fiche d'un prestataire (réservation directe, règles et maquette validées par Raphael le
// 26/11/2026 : .doc/ihm/maquette-reservation-directe.html ; RM-RENDEZ-VOUS.md § « Réservation directe ») :
// métier, durée, jour, heure (seulement ses créneaux libres), lieu, paiement, total = prix de l'heure × durée.
// « ⚡ Immédiat » : [⚡ Réserver] confirme tout de suite ; « Sur demande » : [Envoyer la demande], 24 h pour lui.
// Par carte : la page de paiement de Stripe s'ouvre ensuite (comme pour une proposition acceptée).
import AppChargement from '../ui/AppChargement.vue'
import { computed, ref, watch } from 'vue'
import { appelerServeur, messageErreur } from '../../api'
import { aParis, jourLisible } from '../../outils/agenda'
import { euros } from '../../outils/prix'
import type { PrestatairePublic } from '../../outils/recherche'
import { DUREES, type Disponibilites, type Reservee, phraseReservation, texteDuree } from '../../outils/reservations'
import CarteAdresse from '../CarteAdresse.vue'
import PastilleReservation from '../prestataire/PastilleReservation.vue'
import AppAlerte from '../ui/AppAlerte.vue'
import AppCase from '../ui/AppCase.vue'
import AppBouton from '../ui/AppBouton.vue'
import AppFenetre from '../ui/AppFenetre.vue'

const props = defineProps<{ ouverte: boolean; prestataire: PrestatairePublic; prenom: string }>()
const emit = defineEmits<{ fermer: [] }>()

const reservables = computed(() => props.prestataire.metiers.filter((m) => m.reservable))
const metierId = ref<number | null>(null)
const duree = ref(120)
const dispo = ref<Disponibilites | null>(null)
const jour = ref<string | null>(null)
const debut = ref<string | null>(null)
const lieu = ref<'chez_client' | 'chez_moi'>('chez_client')
const paiement = ref<'especes' | 'carte'>('especes')
const chargement = ref(false)
const envoi = ref(false)
const erreur = ref('')
const risquesAcceptes = ref(false) // sans SIRET : la case du client (10/12/2026)
const reservee = ref<Reservee | null>(null)

// À chaque ouverture : tout repart de zéro, sur son premier métier réservable
watch(
  () => props.ouverte,
  (ouverte) => {
    if (!ouverte) return
    reservee.value = null
    erreur.value = ''
    debut.value = null
    risquesAcceptes.value = false
    metierId.value = reservables.value[0]?.id ?? null
    charger()
  },
  { immediate: true },
)

async function charger() {
  if (metierId.value === null) return
  chargement.value = true
  erreur.value = ''
  try {
    const recu = await appelerServeur<Disponibilites>(`/api/prestataires/${props.prestataire.id}/reservation?metier_id=${metierId.value}&duree=${duree.value}`)
    dispo.value = recu
    if (!recu.lieux.includes(lieu.value)) lieu.value = recu.lieux[0] ?? 'chez_client'
    if (!recu.modes_paiement.includes(paiement.value)) paiement.value = 'especes'
    // Garde le jour choisi s'il a encore des créneaux, sinon le premier jour qui en a
    const garde = recu.jours.find((j) => j.jour === jour.value && j.debuts.length)
    jour.value = garde?.jour ?? recu.jours.find((j) => j.debuts.length)?.jour ?? null
    if (debut.value && !recu.jours.some((j) => j.debuts.includes(debut.value!))) debut.value = null
  } catch (e) {
    dispo.value = null
    erreur.value = messageErreur(e)
  } finally {
    chargement.value = false
  }
}
watch([metierId, duree], () => {
  debut.value = null
  charger()
})

const leJour = computed(() => dispo.value?.jours.find((j) => j.jour === jour.value) ?? null)
// Les heures du jour, rangées en matin / après-midi / soir (jusqu'à 48 créneaux d'un quart d'heure)
const moments = computed(() => {
  const groupes: { nom: string; heures: { iso: string; texte: string }[] }[] = [
    { nom: 'Matin', heures: [] }, { nom: 'Après-midi', heures: [] }, { nom: 'Soir', heures: [] },
  ]
  for (const iso of leJour.value?.debuts ?? []) {
    const h = aParis(iso).heure
    const n = Number(h.slice(0, 2))
    groupes[n < 12 ? 0 : n < 18 ? 1 : 2].heures.push({ iso, texte: h.replace(':', ' h ') })
  }
  return groupes.filter((g) => g.heures.length)
})
function jourCourt(j: string) {
  const [nom, numero] = jourLisible(j).split(' ')
  return { nom: nom.slice(0, 3), numero }
}
const quand = computed(() => (debut.value ? `${jourLisible(aParis(debut.value).jour)} à ${aParis(debut.value).heure.replace(':', ' h ')}` : ''))

async function reserver() {
  if (!debut.value || metierId.value === null) return
  envoi.value = true
  erreur.value = ''
  try {
    const r = await appelerServeur<Reservee>(`/api/prestataires/${props.prestataire.id}/reserver`, {
      metier_id: metierId.value, debut: debut.value, duree_minutes: duree.value, lieu: lieu.value, mode_paiement: paiement.value,
      risques_acceptes: risquesAcceptes.value,
    })
    if (r.adresse_paiement) {
      window.location.href = r.adresse_paiement // page de paiement de Stripe ; retour sur « Mes rendez-vous »
      return
    }
    reservee.value = r
  } catch (e) {
    erreur.value = messageErreur(e) // ex. « Ce créneau n'est plus libre : choisissez-en un autre. »
    if (/plus libre/.test(erreur.value)) charger()
  } finally {
    envoi.value = false
  }
}
const limite = computed(() => {
  const r = reservee.value?.reponse_avant
  return r ? `${jourLisible(aParis(r).jour)} à ${aParis(r).heure.replace(':', ' h ')}` : ''
})
</script>

<template>
  <AppFenetre :ouverte="ouverte" :titre="`Réserver ${prenom}`" large @fermer="emit('fermer')">
    <!-- Après : c'est réservé, ou la demande est partie -->
    <div v-if="reservee" class="flex flex-col gap-3 text-texte">
      <div v-if="reservee.statut === 'confirme'" class="bandeau b-ok">✓ C’est réservé : {{ quand }} ({{ texteDuree(duree) }}, {{ euros(dispo?.prix_centimes ?? 0) }}).</div>
      <div v-else class="bandeau resa-attente">Demande envoyée à {{ prenom }}. Il a jusqu’au {{ limite }} pour l’accepter ; l’horaire vous est gardé.</div>
      <p class="doux petit">Un mail vous le confirme. Retrouvez-le dans « Mes rendez-vous »{{ reservee.statut === 'en_attente' ? ' : vous pouvez annuler la demande à tout moment' : '' }}.</p>
    </div>

    <div v-else class="resa flex flex-col gap-4 text-texte">
      <div class="flex flex-wrap items-center gap-2">
        <PastilleReservation v-if="dispo" :immediat="dispo.immediat" />
        <span v-if="dispo" class="doux petit">{{ phraseReservation(dispo.immediat, prenom) }}</span>
      </div>

      <label v-if="reservables.length > 1" class="champ">
        <span class="resa-titre">Métier</span>
        <select v-model="metierId" class="resa-select">
          <option v-for="m in reservables" :key="m.id" :value="m.id">{{ m.nom }}{{ m.prix_centimes ? ` · ${euros(m.prix_centimes)}/h` : '' }}</option>
        </select>
      </label>

      <div class="champ">
        <span class="resa-titre">Durée</span>
        <div class="chips">
          <button v-for="d in DUREES" :key="d" type="button" class="chip" :class="{ on: duree === d }" :aria-pressed="duree === d" @click="duree = d">{{ texteDuree(d) }}</button>
        </div>
      </div>

      <div class="champ">
        <span class="resa-titre">Jour</span>
        <div class="resa-jours">
          <button
            v-for="j in dispo?.jours ?? []"
            :key="j.jour"
            type="button"
            :aria-pressed="jour === j.jour"
            :disabled="!j.debuts.length"
            :title="j.debuts.length ? `${j.debuts.length} créneaux libres` : 'Complet ou fermé'"
            @click="jour = j.jour; debut = null"
          >
            <small>{{ jourCourt(j.jour).nom }}</small><b>{{ jourCourt(j.jour).numero }}</b><small>{{ j.debuts.length ? `${j.debuts.length} libres` : 'complet' }}</small>
          </button>
        </div>
        <p v-if="dispo && !dispo.jours.some((j) => j.debuts.length)" class="doux petit">Aucun créneau de {{ texteDuree(duree) }} dans les 14 prochains jours : essayez une durée plus courte, ou écrivez à {{ prenom }}.</p>
      </div>

      <div v-if="moments.length" class="champ">
        <span class="resa-titre">Heure <span class="doux petit">(créneaux libres de son agenda, pour {{ texteDuree(duree) }})</span></span>
        <div v-for="g in moments" :key="g.nom" class="resa-moment">
          <small class="doux">{{ g.nom }}</small>
          <div class="chips">
            <button v-for="h in g.heures" :key="h.iso" type="button" class="chip" :class="{ on: debut === h.iso }" :aria-pressed="debut === h.iso" @click="debut = h.iso">{{ h.texte }}</button>
          </div>
        </div>
      </div>

      <div v-if="dispo && dispo.lieux.length > 1" class="champ">
        <span class="resa-titre">Où ?</span>
        <div class="chips">
          <button type="button" class="chip" :class="{ on: lieu === 'chez_client' }" @click="lieu = 'chez_client'">Chez moi</button>
          <button type="button" class="chip" :class="{ on: lieu === 'chez_moi' }" @click="lieu = 'chez_moi'">Chez {{ prenom }}</button>
        </div>
      </div>
      <CarteAdresse
        v-if="lieu === 'chez_client'"
        titre="Votre adresse"
        chemin="/api/moi/adresse"
        texte-vide="Le prestataire vient chez vous : indiquez votre adresse (gardée pour les prochaines fois)."
        texte-ajouter="Ajouter mon adresse"
        texte-effacer="Effacer"
        note="Le prestataire la verra une fois le rendez-vous pris."
      />
      <p v-else class="doux petit">L’adresse de {{ prenom }} vous sera donnée une fois le rendez-vous pris.</p>

      <div v-if="dispo && dispo.modes_paiement.length > 1" class="champ">
        <span class="resa-titre">Paiement</span>
        <div class="chips">
          <button type="button" class="chip" :class="{ on: paiement === 'especes' }" @click="paiement = 'especes'">Sur place</button>
          <button type="button" class="chip" :class="{ on: paiement === 'carte' }" @click="paiement = 'carte'">Par carte maintenant</button>
        </div>
        <p v-if="paiement === 'carte'" class="doux petit">
          {{ dispo.immediat ? `Payé maintenant, versé à ${prenom} 48 h après le rendez-vous.` : `Payé maintenant, remboursé si ${prenom} refuse ou ne répond pas en 24 h.` }}
        </p>
      </div>

      <div v-if="dispo" class="resa-total">
        <span>{{ texteDuree(duree) }} × {{ euros(dispo.prix_heure_centimes) }}/h</span>
        <b>{{ euros(dispo.prix_centimes) }}</b>
      </div>
      <AppChargement v-if="chargement" texte="Recherche des créneaux libres" />
      <AppCase v-if="prestataire.case_client && !reservee" v-model="risquesAcceptes" :texte="prestataire.case_client" />
      <AppAlerte v-if="erreur">{{ erreur }}</AppAlerte>
    </div>

    <template #pied>
      <AppBouton v-if="reservee" @click="emit('fermer'); $router.push('/rendez-vous')">Voir mes rendez-vous</AppBouton>
      <template v-else>
        <AppBouton variante="secondaire" @click="emit('fermer')">Annuler</AppBouton>
        <AppBouton
          :occupe="envoi"
          :variante="debut && (!prestataire.case_client || risquesAcceptes) ? 'principal' : 'verrouille'"
          :raison-verrou="debut ? 'Cochez d’abord la case.' : 'Choisissez d’abord une heure.'"
          @click="reserver"
        >
          {{ dispo?.immediat ? '⚡ Réserver' : 'Envoyer la demande' }}
        </AppBouton>
      </template>
    </template>
  </AppFenetre>
</template>
