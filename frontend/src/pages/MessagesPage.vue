<script setup lang="ts">
// Messages (.doc/ihm/RM-MESSAGES-IHM.md ; RM-MESSAGERIE.md) : /messages = deux sous-onglets, « Conversations » (la liste)
// et « Notifications » (ce que rafals annonce, lot 19.2) ; /messages/12 = le fil avec Karim (ou Marie D.), ses
// propositions, et les messages tout faits (lot 19.2 : plus de texte libre ni de photo).
// Comme la grande maquette (10/11/2026) : la liste sur une page, chaque conversation sur la sienne (« ‹ Messages »),
// les bulles, puis la barre d'écriture collée en bas.
import AppSquelette from '../components/ui/AppSquelette.vue'
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import AppVide from '../components/ui/AppVide.vue'
import { useRoute, useRouter } from 'vue-router'
import { appelerServeur, ErreurServeur, messageErreur } from '../api'
import FenetreTexte, { type DemandeTexte } from '../components/FenetreTexte.vue'
import FenetreAvis from '../components/avis/FenetreAvis.vue'
import CarteProposition from '../components/messagerie/CarteProposition.vue'
import CarteReservation from '../components/messagerie/CarteReservation.vue'
import FenetreProposerRendezVous from '../components/rendez-vous/FenetreProposerRendezVous.vue'
import FenetreReserver from '../components/rendez-vous/FenetreReserver.vue'
import type { PrestatairePublic } from '../outils/recherche'
import type { Reservee } from '../outils/reservations'
import FenetreProposition from '../components/messagerie/FenetreProposition.vue'
import AppAlerte from '../components/ui/AppAlerte.vue'
import AppBadge from '../components/ui/AppBadge.vue'
import AppBouton from '../components/ui/AppBouton.vue'
import AppFenetre from '../components/ui/AppFenetre.vue'
import AppIcone from '../components/ui/AppIcone.vue'
import AppOnglets from '../components/ui/AppOnglets.vue'
import ListeNotifications from '../components/messagerie/ListeNotifications.vue'
import { useCloche } from '../composables/useCloche'
import { formaterTelephone, lienTelephone } from '../outils/telephone'
import { useCompte } from '../composables/useCompte'
import { useConnexionRequise } from '../composables/useConnexionRequise'
import { useMessage } from '../composables/useMessage'
import { useNonLus } from '../composables/useNonLus'
import { texteNote } from '../outils/avis'
import { formaterDate, formaterDateHeure, monFuseau } from '../outils/dates'
import { type DemandeVisible, texteBudget, texteQuand } from '../outils/demandes'
import AppInitiales from '../components/ui/AppInitiales.vue'
import {
  type ANoter, type ChoixToutFait, type ConversationResumee, type ConversationVisible, type MessageVisible, type PropositionVisible,
  type ReservationDuFil, repeteUneCarte,
} from '../outils/messagerie'

const RAFRAICHIR_MS = 15000 // le fil se relit tout seul : les nouveaux messages arrivent sans recharger la page

const route = useRoute()
const routeur = useRouter()
const { compte } = useCompte()
const { afficherMessage } = useMessage()
const { actualiserNonLus } = useNonLus()
const { nonLues: notificationsNonLues } = useCloche()
// Les deux sous-onglets de « Messages » (lot 19.2, demande de Raphael du 08/12/2026)
const ONGLETS = [
  { id: 'conversations', texte: 'Conversations' },
  { id: 'notifications', texte: 'Notifications' },
] as const
const onglet = ref('conversations')
const compteursOnglets = computed(() => ({ conversations: nonLues.value, notifications: notificationsNonLues.value }))

const conversationId = computed(() => (route.params.id ? Number(route.params.id) : null))
const liste = ref<ConversationResumee[] | null>(null)
const conversation = ref<ConversationVisible | null>(null)
// Le profil de l'autre personne (11/12/2026) : un client ouvre la page du prestataire ; un prestataire, la page
// publique du client (« Marie D. », membre depuis, ses avis). Ex. /prestataires/12 ou /clients/34/avis
const profilDeLAutre = computed(() =>
  conversation.value?.cote === 'prestataire' ? `/clients/${conversation.value.client_id}/avis` : `/prestataires/${conversation.value?.prestataire_id}`,
)
const propositions = ref<PropositionVisible[]>([])
// Réservations directes entre nous deux, en cartes dans le fil (11/12/2026)
const reservations = ref<ReservationDuFil[]>([])
// Le client réserve depuis la conversation, comme sur la page du prestataire (11/12/2026) : seulement si ce
// prestataire a un prix de l'heure et des horaires pour au moins un métier (sinon [Réserver] n'existe nulle part)
const prestatairePublic = ref<PrestatairePublic | null>(null)
const reservable = computed(() => !!prestatairePublic.value?.metiers.some((m) => m.reservable))
const prenomPrestataire = computed(() => conversation.value?.avec.replace(/^ZZTEST\s+/, '').split(/\s+/)[0] ?? '')
const fenetreReserver = ref(false)
// [Proposer un rendez-vous] (11/12/2026) : jour, heure et prix au choix du client, toujours « Sur demande »
const fenetreProposerRdv = ref(false)
function reservationFaite(r: Reservee) {
  fenetreReserver.value = false
  fenetreProposerRdv.value = false
  afficherMessage(r.statut === 'confirme' ? 'Réservation confirmée.' : `Demande envoyée : ${prenomPrestataire.value} doit l'accepter.`)
  charger(true)
}
const demandes = ref<DemandeVisible[]>([])
// Rendez-vous passés entre nous deux, encore notables : une carte « Comment ça s'est passé ? » dans le fil
const aNoter = ref<ANoter[]>([])
const cibleAvis = ref<{ rendezVousId: number; avis: null; prestataire: string; quoi: string; versClient: boolean } | null>(null)
const joursRestants = (jusquAu: string) => Math.max(0, Math.ceil((new Date(jusquAu).getTime() - Date.now()) / 86400000))
const erreur = ref('')
// « 2 conversations non lues. » ; à côté de chaque ligne, le jour du dernier message (« 12/11 »)
const nonLues = computed(() => (liste.value ?? []).filter((c) => c.non_lus).length)
useConnexionRequise() // un visiteur est mené à « Se connecter », puis revient ici
const jourCourtDe = (iso: string | null) => (iso ? new Date(iso).toLocaleDateString('fr-FR', { day: '2-digit', month: '2-digit', timeZone: monFuseau() }) : '')

// Messages tout faits (lot 19.2) : la liste de ce que je peux envoyer ici, ouverte par [Envoyer un message]
const choix = ref<ChoixToutFait[]>([])
const choixOuverts = ref(false)
const erreurEnvoi = ref('')
const envoiEnCours = ref(false)
const basDuFil = ref<HTMLElement | null>(null)

const fenetreProposition = ref(false)
// Le prestataire répond à une réservation par un autre prix : sa proposition partie, la réservation est refusée
const reponduParAutrePrix = ref<ReservationDuFil | null>(null)
function proposerAutrePrix(r: ReservationDuFil) {
  reponduParAutrePrix.value = r
  fenetreProposition.value = true
}
async function propositionEnvoyee() {
  fenetreProposition.value = false
  const r = reponduParAutrePrix.value
  reponduParAutrePrix.value = null
  if (r) {
    await appelerServeur(`/api/moi/prestataire/rendez-vous/${r.id}/refuser`, { motif: 'Je vous propose un autre prix : voir ma proposition.' })
      .catch((e) => afficherMessage(messageErreur(e), 'erreur'))
  }
  charger(true)
}
// Venu de [Faire une proposition] sur une demande (?proposition=1, 25/11/2026) : la fenêtre s'ouvre tout de suite
watch(
  () => conversation.value?.cote,
  (cote) => {
    if (cote !== 'prestataire' || route.query.proposition !== '1') return
    fenetreProposition.value = true
    routeur.replace({ query: {} })
  },
)
const aBloquer = ref(false)
// [Plus…] montre « Signaler… » et « Bloquer… », rangés pour ne pas encombrer le haut du fil
const plusOuvert = ref(false)
const aSignaler = ref<DemandeTexte | null>(null)

// Messages et propositions mêlés, du plus ancien au plus récent
type Element = { cle: string; quand: string; message?: MessageVisible; proposition?: PropositionVisible; noter?: ANoter; reservation?: ReservationDuFil }
const fil = computed<Element[]>(() => {
  const messages = (conversation.value?.messages ?? [])
    .filter((m) => !(m.genre === 'information' && repeteUneCarte(m.texte)))
    .map((m) => ({ cle: `m${m.id}`, quand: m.cree_le, message: m }))
  const cartes = propositions.value.map((p) => ({ cle: `p${p.id}`, quand: p.cree_le, proposition: p }))
  const notes = aNoter.value.map((n) => ({ cle: `n${n.rendez_vous_id}`, quand: n.quand, noter: n }))
  const resas = reservations.value.map((r) => ({ cle: `r${r.id}`, quand: r.cree_le, reservation: r }))
  return [...messages, ...cartes, ...notes, ...resas].sort((a, b) => a.quand.localeCompare(b.quand))
})
// Le prestataire propose pour une demande encore ouverte à laquelle il a répondu
const demandesOuvertes = computed(() => demandes.value.filter((d) => d.peut_repondre))

async function charger(defiler = false) {
  if (!compte.value) return
  try {
    if (conversationId.value === null) {
      liste.value = await appelerServeur<ConversationResumee[]>('/api/moi/conversations')
      conversation.value = null
    } else {
      const id = conversationId.value
      const avant = conversation.value?.messages.length ?? 0
      const [lue, sesPropositions, sesDemandes, sesNotes, sesChoix, sesReservations] = await Promise.all([
        appelerServeur<ConversationVisible>(`/api/conversations/${id}`),
        appelerServeur<PropositionVisible[]>(`/api/conversations/${id}/propositions`),
        appelerServeur<DemandeVisible[]>(`/api/conversations/${id}/demandes`),
        appelerServeur<ANoter[]>(`/api/conversations/${id}/a-noter`),
        appelerServeur<ChoixToutFait[]>(`/api/conversations/${id}/tout-faits`),
        appelerServeur<ReservationDuFil[]>(`/api/conversations/${id}/reservations`),
      ])
      if (id !== conversationId.value) return // on a changé de page pendant la lecture
      conversation.value = lue
      propositions.value = sesPropositions
      demandes.value = sesDemandes
      aNoter.value = sesNotes
      choix.value = sesChoix
      reservations.value = sesReservations
      // Côté client : la page du prestataire dit s'il peut être réservé (une fois par conversation ouverte)
      if (lue.cote === 'client' && prestatairePublic.value?.id !== lue.prestataire_id) {
        prestatairePublic.value = await appelerServeur<PrestatairePublic>(`/api/prestataires/${lue.prestataire_id}`).catch(() => null)
      }
      if (defiler || lue.messages.length > avant) nextTick(() => basDuFil.value?.scrollIntoView({ block: 'end' }))
      // La liste de gauche, relue après le fil : la conversation ouverte n'y compte plus comme « non lue »
      liste.value = await appelerServeur<ConversationResumee[]>('/api/moi/conversations')
    }
    erreur.value = ''
    actualiserNonLus()
  } catch (e) {
    erreur.value = messageErreur(e)
    if (e instanceof ErreurServeur && e.statut === 404) conversation.value = null
  }
}

let minuteur: ReturnType<typeof setInterval> | undefined
onMounted(() => {
  charger(true)
  minuteur = setInterval(() => document.visibilityState === 'visible' && charger(), RAFRAICHIR_MS)
})
onBeforeUnmount(() => clearInterval(minuteur))
watch([conversationId, compte], () => {
  conversation.value = null
  propositions.value = []
  erreurEnvoi.value = ''
  choixOuverts.value = false
  plusOuvert.value = false
  charger(true)
})

// Envoyer un message tout fait, ou répondre en un clic à une question de l'autre (repondA = la question)
async function envoyer(code: string, repondA: number | null = null) {
  if (envoiEnCours.value || !conversation.value) return
  erreurEnvoi.value = ''
  envoiEnCours.value = true
  try {
    conversation.value = await appelerServeur<ConversationVisible>(`/api/conversations/${conversation.value.id}/tout-faits`, {
      code, repond_a_id: repondA,
    })
    choixOuverts.value = false
    nextTick(() => basDuFil.value?.scrollIntoView({ block: 'end' }))
  } catch (e) {
    erreurEnvoi.value = messageErreur(e) // ex. « Vous avez déjà posé cette question : attendez la réponse. »
  } finally {
    envoiEnCours.value = false
  }
}

async function bloquer(oui: boolean) {
  if (!conversation.value) return
  try {
    conversation.value = await appelerServeur<ConversationVisible>(`/api/conversations/${conversation.value.id}/${oui ? 'bloquer' : 'debloquer'}`, {})
    afficherMessage(oui ? 'Personne bloquée : plus aucun message ne passe.' : 'Conversation débloquée.')
  } catch (e) {
    afficherMessage(messageErreur(e), 'erreur')
  }
  aBloquer.value = false
}

function signaler() {
  if (!conversation.value) return
  aSignaler.value = {
    titre: `Signaler ${conversation.value.avec}`,
    explication: 'L’administrateur de rafals lira cette conversation pour juger. Votre nom n’est pas donné à l’autre personne.',
    etiquette: 'Que se passe-t-il ?',
    aide: 'ex. « Il insiste pour être payé avant de venir ». De 10 à 1000 caractères.',
    chemin: `/api/conversations/${conversation.value.id}/signaler`,
    cle: 'motif',
    bouton: 'Signaler',
    danger: true,
    reussite: 'Conversation signalée : l’administrateur va regarder.',
  }
}

// ---------- Supprimer un de mes messages (demande de Raphael du 26/11/2026) ----------
// Ordinateur : clic droit sur ma bulle. Téléphone : appui long (une demi-seconde). Un petit menu « Supprimer » s'ouvre
// là où l'on a appuyé, puis une fenêtre demande confirmation. Le message disparaît chez les deux (« Message supprimé »).
const APPUI_LONG_MS = 500
const menuMessage = ref<{ message: MessageVisible; x: number; y: number } | null>(null)
const aSupprimer = ref<MessageVisible | null>(null)
const suppressionEnCours = ref(false)
let minuteurAppui: ReturnType<typeof setTimeout> | undefined
let departAppui: { x: number; y: number } | null = null

const supprimable = (m: MessageVisible) => m.de_moi && !m.supprime

function ouvrirMenu(m: MessageVisible, x: number, y: number) {
  if (!supprimable(m)) return
  // Le menu (176 px de large) reste dans l'écran, même près du bord droit ou du bas
  menuMessage.value = { message: m, x: Math.min(x, window.innerWidth - 184), y: Math.min(y, window.innerHeight - 64) }
}

function appuyer(evenement: PointerEvent, m: MessageVisible) {
  if (evenement.pointerType === 'mouse' || !supprimable(m)) return // la souris passe par le clic droit
  departAppui = { x: evenement.clientX, y: evenement.clientY }
  clearTimeout(minuteurAppui)
  minuteurAppui = setTimeout(() => {
    ouvrirMenu(m, departAppui!.x, departAppui!.y)
    navigator.vibrate?.(15) // petit retour sous le doigt, sur les téléphones qui le permettent
  }, APPUI_LONG_MS)
}

function bouger(evenement: PointerEvent) {
  // Le doigt glisse (on fait défiler le fil) : ce n'est pas un appui long
  if (departAppui && Math.hypot(evenement.clientX - departAppui.x, evenement.clientY - departAppui.y) > 10) lacher()
}

function lacher() {
  clearTimeout(minuteurAppui)
  departAppui = null
}

function fermerMenu() {
  menuMessage.value = null
}

async function supprimer() {
  if (!aSupprimer.value || suppressionEnCours.value) return
  suppressionEnCours.value = true
  try {
    conversation.value = await appelerServeur<ConversationVisible>(`/api/messages/${aSupprimer.value.id}/supprimer`, {})
    afficherMessage('Message supprimé.')
  } catch (e) {
    afficherMessage(messageErreur(e), 'erreur')
  } finally {
    suppressionEnCours.value = false
    aSupprimer.value = null
  }
}

// Le menu se ferme au clic ailleurs, avec Échap, ou quand le fil défile
const fermerSurEchap = (e: KeyboardEvent) => e.key === 'Escape' && fermerMenu()
onMounted(() => {
  document.addEventListener('pointerdown', fermerMenu)
  document.addEventListener('keydown', fermerSurEchap)
  window.addEventListener('scroll', fermerMenu, true)
})
onBeforeUnmount(() => {
  clearTimeout(minuteurAppui)
  document.removeEventListener('pointerdown', fermerMenu)
  document.removeEventListener('keydown', fermerSurEchap)
  window.removeEventListener('scroll', fermerMenu, true)
})
</script>

<template>
  <div class="page">
    <!-- ---------- La liste des conversations (grande maquette : une ligne par personne) ---------- -->
    <template v-if="conversationId === null">
      <div class="tete">
        <h1>Messages</h1>
      </div>
      <AppOnglets v-model="onglet" :onglets="ONGLETS" :compteurs="compteursOnglets" />
      <ListeNotifications v-if="onglet === 'notifications'" />
      <template v-else>
      <p v-if="liste">{{ nonLues ? `${nonLues} conversation${nonLues > 1 ? 's' : ''} non lue${nonLues > 1 ? 's' : ''}.` : 'Tout est lu.' }}</p>
      <AppAlerte v-if="erreur">{{ erreur }}</AppAlerte>
      <div v-if="liste?.length" class="liste">
        <RouterLink v-for="c in liste" :key="c.id" class="ligne" :to="`/messages/${c.id}`">
          <AppInitiales :nom="c.avec" />
          <div class="txt">
            <b>{{ c.avec }}<AppBadge v-if="c.bloquee" etat="neutre" class="ml-2">bloquée</AppBadge></b>
            <span>{{ c.apercu || 'Aucun message pour l’instant.' }}</span>
          </div>
          <span class="fin petit">
            <span v-if="c.non_lus" class="point" aria-label="Non lu" />{{ jourCourtDe(c.dernier_message_le) }}
          </span>
        </RouterLink>
      </div>
      <AppVide
        v-else-if="liste"
        titre="Aucune conversation"
        :bouton="compte?.prestataire_id ? 'Voir les demandes' : 'Publier une demande'"
        :vers="compte?.prestataire_id ? '/demandes' : '/demandes/nouvelle'"
      />
      <AppSquelette v-else-if="!erreur" forme="ligne" :nombre="5" etiquette="Chargement des conversations" />
      </template>
    </template>

    <!-- ---------- Une conversation ---------- -->
    <template v-else>
      <RouterLink class="retour" to="/messages"><AppIcone nom="retour" />Messages</RouterLink>
      <AppAlerte v-if="erreur">{{ erreur }}</AppAlerte>
      <template v-if="conversation">
        <div class="flex flex-wrap items-center gap-3">
          <!-- 11/12/2026 (demande de Raphael) : la photo et le nom mènent au profil de l'autre personne -->
          <RouterLink :to="profilDeLAutre" class="mr-auto flex min-w-0 items-center gap-3 rounded-[12px] text-inherit no-underline hover:opacity-80" :title="`Voir le profil de ${conversation.avec}`">
            <AppInitiales :nom="conversation.avec" />
            <div class="flex min-w-0 flex-col">
              <h1 class="flex items-center gap-1" style="font-size: 20px">{{ conversation.avec }}<AppIcone nom="suite" class="size-4 shrink-0 opacity-60" /></h1>
              <span class="doux petit">
                <template v-if="conversation.avec_avis">{{ texteNote(conversation.avec_note, conversation.avec_avis) }} · </template>Voir le profil
              </span>
            </div>
          </RouterLink>
          <AppBouton variante="secondaire" petit @click="plusOuvert = !plusOuvert">Plus…</AppBouton>
          <div v-if="plusOuvert" class="btns w-full justify-end">
            <AppBouton variante="secondaire" petit @click="signaler">Signaler…</AppBouton>
            <AppBouton v-if="!conversation.bloquee" variante="danger" petit @click="aBloquer = true">Bloquer…</AppBouton>
            <AppBouton v-else-if="conversation.bloquee_par_moi" variante="secondaire" petit @click="bloquer(false)">Débloquer</AppBouton>
          </div>
        </div>

        <!-- Les demandes dont on parle, rappelées en haut -->
        <p v-for="d in demandes" :key="d.id" class="dmd-vide petit">
          Demande : <b style="color: var(--texte)">{{ d.titre }}</b> · {{ d.ville }} · {{ texteQuand(d) }}<template v-if="d.budget_centimes">
            · budget {{ texteBudget(d.budget_centimes) }}</template>
        </p>

        <div class="conv" aria-live="polite">
          <template v-for="element in fil" :key="element.cle">
            <CarteReservation
              v-if="element.reservation"
              :reservation="element.reservation"
              :cote="conversation.cote"
              :avec="conversation.avec"
              :fuseau-autre="conversation.fuseau_autre"
              @change="charger(true)"
              @autre-prix="proposerAutrePrix"
            />
            <CarteProposition
              v-else-if="element.proposition"
              :proposition="element.proposition"
              :cote="conversation.cote"
              :avec="conversation.avec"
              :fuseau-autre="conversation.fuseau_autre"
              @change="charger(true)"
            />
            <div v-else-if="element.noter" class="carte flex flex-col gap-2 p-[18px]" :class="element.noter.deja_note ? 'opacity-80' : ''">
              <span class="doux petit">Rendez-vous passé · {{ element.noter.titre }} · {{ formaterDate(element.noter.debut) }}</span>
              <b>Comment ça s'est passé avec {{ conversation.avec }} ?</b>
              <div v-if="element.noter.deja_note"><AppBadge etat="ok">avis laissé</AppBadge></div>
              <div v-else class="btns" style="align-items: center">
                <AppBouton
                  petit
                  @click="cibleAvis = {
                    rendezVousId: element.noter.rendez_vous_id, avis: null, prestataire: conversation.avec,
                    quoi: `${element.noter.titre} · ${formaterDate(element.noter.debut)}`, versClient: conversation.cote === 'prestataire',
                  }"
                >
                  Noter {{ conversation.avec }}
                </AppBouton>
                <span class="doux petit">encore {{ joursRestants(element.noter.jusqu_au) }} jours</span>
              </div>
            </div>
            <p v-else-if="element.message?.genre === 'information'" class="puce p-neutre self-center" style="white-space: normal; text-align: center">
              {{ element.message.texte }}
            </p>
            <div
              v-else-if="element.message"
              class="bulle"
              :class="{ moi: element.message.de_moi, supprime: element.message.supprime, 'a-menu': supprimable(element.message) }"
              @contextmenu="supprimable(element.message!) && ($event.preventDefault(), ouvrirMenu(element.message!, $event.clientX, $event.clientY))"
              @pointerdown="appuyer($event, element.message!)"
              @pointermove="bouger"
              @pointerup="lacher"
              @pointercancel="lacher"
            >
              <span v-if="element.message.texte" class="break-words whitespace-pre-line">{{ element.message.texte }}</span>
              <!-- Téléphone ou e-mail donné en réponse à « contact » : un lien qui appelle ou écrit (3 mois) -->
              <a v-if="element.message.coordonnee" class="lien block font-bold"
                :href="element.message.coordonnee.includes('@') ? `mailto:${element.message.coordonnee}` : lienTelephone(element.message.coordonnee)">
                {{ element.message.coordonnee.includes('@') ? element.message.coordonnee : formaterTelephone(element.message.coordonnee) }}
              </a>
              <span v-if="element.message.repondu" class="doux petit block">Répondu</span>
              <div v-if="element.message.reponses.length" class="mt-2 flex flex-wrap gap-2">
                <AppBouton v-for="r in element.message.reponses" :key="r.code" class="texte-long" petit variante="secondaire" :occupe="envoiEnCours"
                  @click="envoyer(r.code, element.message!.id)">{{ r.texte }}</AppBouton>
              </div>
              <div v-if="element.message.nombre_photos" class="mt-1.5 flex flex-wrap gap-2">
                <a v-for="n in element.message.nombre_photos" :key="n" :href="`/api/messages/${element.message.id}/photos/${n}`" target="_blank" rel="noopener">
                  <img :src="`/api/messages/${element.message.id}/photos/${n}`" :alt="`Photo ${n} du message`" class="size-24 rounded-[12px] object-cover" />
                </a>
              </div>
              <small>
                {{ formaterDateHeure(element.message.cree_le) }}<template v-if="element.message.de_moi"> · {{ element.message.lu ? 'lu' : 'envoyé' }}</template>
              </small>
            </div>
          </template>
          <p v-if="!fil.length" class="doux">Aucun message pour l'instant : choisissez-en un ci-dessous.</p>
          <span ref="basDuFil" />
        </div>

        <AppAlerte v-if="conversation.bloquee" etat="neutre">Conversation bloquée : plus aucun message ne passe.</AppAlerte>
        <template v-else>
          <AppAlerte v-if="erreurEnvoi">{{ erreurEnvoi }}</AppAlerte>
          <!-- Plus de texte libre (lot 19.2) : on choisit un message tout fait. Pour discuter librement : téléphone ou
               e-mail, avec la question « Pouvez-vous me donner votre contact… ? ». -->
          <div class="flex flex-col gap-2">
            <div>
              <AppBouton :variante="choixOuverts ? 'secondaire' : 'principal'" @click="choixOuverts = !choixOuverts">
                <AppIcone nom="envoyer" />{{ choixOuverts ? 'Fermer la liste' : 'Envoyer un message' }}
              </AppBouton>
            </div>
            <div v-if="choixOuverts" class="carte flex flex-wrap gap-2 p-3" role="group" aria-label="Messages tout faits">
              <AppBouton v-for="c in choix" :key="c.code" class="texte-long" petit variante="secondaire" :occupe="envoiEnCours" @click="envoyer(c.code)">{{ c.texte }}</AppBouton>
            </div>
          </div>
          <div v-if="conversation.cote === 'prestataire'">
            <AppBouton variante="accent" @click="fenetreProposition = true">Faire une proposition…</AppBouton>
          </div>
          <!-- 11/12/2026 : le client réserve un jour et une heure ici, comme sur la page du prestataire -->
          <!-- Sans prix de l'heure ou sans horaires : [Proposer un rendez-vous…] (jour, heure et prix au choix) -->
          <div v-else-if="prestatairePublic" class="flex flex-wrap gap-2">
            <AppBouton v-if="reservable" variante="accent" @click="fenetreReserver = true"><AppIcone nom="agenda" />Réserver avec {{ prenomPrestataire }}</AppBouton>
            <AppBouton :variante="reservable ? 'secondaire' : 'accent'" @click="fenetreProposerRdv = true">
              {{ reservable ? 'Proposer un autre jour ou un autre prix' : 'Proposer un rendez-vous' }}
            </AppBouton>
          </div>
        </template>
        <p class="doux petit">
          Pour discuter librement, demandez son contact : rafals ne transmet que des messages tout faits.
        </p>
      </template>
    </template>

    <FenetreProposition
      v-if="conversation?.cote === 'prestataire'"
      :ouverte="fenetreProposition"
      :conversation-id="conversation.id"
      :avec="conversation.avec"
      :demandes="demandesOuvertes"
      @fermer="(fenetreProposition = false), (reponduParAutrePrix = null)"
      @envoyee="propositionEnvoyee"
    />
    <FenetreReserver
      v-if="conversation?.cote === 'client' && prestatairePublic && reservable"
      :ouverte="fenetreReserver"
      :prestataire="prestatairePublic"
      :prenom="prenomPrestataire"
      @fermer="fenetreReserver = false"
      @reservee="reservationFaite"
    />
    <FenetreProposerRendezVous
      v-if="conversation?.cote === 'client' && prestatairePublic"
      :ouverte="fenetreProposerRdv"
      :prestataire="prestatairePublic"
      :prenom="prenomPrestataire"
      @fermer="fenetreProposerRdv = false"
      @reservee="reservationFaite"
    />
    <AppFenetre :ouverte="aBloquer" titre="Bloquer cette personne ?" @fermer="aBloquer = false">
      Plus aucun message ne passera, dans les deux sens. Les rendez-vous déjà pris restent.
      <template #pied>
        <button type="button" class="btn btn-danger" @click="bloquer(true)">Bloquer</button>
        <AppBouton variante="secondaire" @click="aBloquer = false">Annuler</AppBouton>
      </template>
    </AppFenetre>
    <!-- Le petit menu du clic droit / de l'appui long, à l'endroit touché -->
    <div
      v-if="menuMessage"
      class="menu menu-pointe"
      role="menu"
      :style="{ left: `${menuMessage.x}px`, top: `${menuMessage.y}px` }"
      @pointerdown.stop
    >
      <button type="button" role="menuitem" class="text-[var(--erreur)]" @click="(aSupprimer = menuMessage.message), fermerMenu()">
        Supprimer
      </button>
    </div>
    <AppFenetre :ouverte="!!aSupprimer" titre="Supprimer ce message pour vous deux ?" @fermer="aSupprimer = null">
      {{ conversation?.avec }} verra « Message supprimé » à sa place. On ne peut pas le faire revenir.
      <template #pied>
        <button type="button" class="btn btn-danger" :disabled="suppressionEnCours" @click="supprimer">Supprimer</button>
        <AppBouton variante="secondaire" @click="aSupprimer = null">Annuler</AppBouton>
      </template>
    </AppFenetre>
    <FenetreTexte :demande="aSignaler" @fermer="aSignaler = null" @fait="aSignaler = null" />
    <FenetreAvis :cible="cibleAvis" @fermer="cibleAvis = null" @enregistre="(cibleAvis = null), charger()" />
  </div>
</template>
