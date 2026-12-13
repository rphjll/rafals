<script setup lang="ts">
// Page publique d'un prestataire (.doc/ihm/RM-PRESTATAIRE-PUBLIC-IHM.md ; RM-RECHERCHE.md) : profil, photos de son travail et avis.
// Jamais le téléphone, le mail ni la rue : ils sont donnés après une réservation.
import AppChargement from '../components/ui/AppChargement.vue'
import { computed, ref, watch } from 'vue'
import { versConnexion } from '../composables/useConnexionRequise'
import { useRoute, useRouter } from 'vue-router'
import { appelerServeur, messageErreur } from '../api'
import AvisAffiche from '../components/avis/AvisAffiche.vue'
import PastillesComportement from '../components/avis/PastillesComportement.vue'
import FenetreDemandeDevis from '../components/devis/FenetreDemandeDevis.vue'
import BoutonAbonnement from '../components/prestataire/BoutonAbonnement.vue'
import PastilleReservation from '../components/prestataire/PastilleReservation.vue'
import SignalerDiplome from '../components/prestataire/SignalerDiplome.vue'
import FenetreReserver from '../components/rendez-vous/FenetreReserver.vue'
import AppAlerte from '../components/ui/AppAlerte.vue'
import AppBouton from '../components/ui/AppBouton.vue'
import AppIcone from '../components/ui/AppIcone.vue'
import BoutonSignaler from '../components/BoutonSignaler.vue'
import { useCompte } from '../composables/useCompte'
import { useMessage } from '../composables/useMessage'
import { useReferencement } from '../composables/useReferencement'
import { type AvisPublic, etoiles } from '../outils/avis'
import { couleurDe } from '../outils/noms'
import { euros } from '../outils/prix'
import { VERROU_SIRET, lieuPourUnClient } from '../outils/prestataires'
import { phraseReservation } from '../outils/reservations'
import { type PrestatairePublic, adressePhotoTravail, noteLisible } from '../outils/recherche'
import { formaterTelephone, lienTelephone } from '../outils/telephone'

const route = useRoute()
const routeur = useRouter()
const { compte } = useCompte()
const prestataire = ref<PrestatairePublic | null>(null)
const erreur = ref('')
// Avis : les 10 plus récents, puis [Voir plus d'avis]
const AVIS_PAR_PAGE = 10
const avis = ref<AvisPublic[]>([])
const nombreAffiches = ref(AVIS_PAR_PAGE)

watch(
  () => route.params.id,
  async (id) => {
    erreur.value = ''
    try {
      ;[prestataire.value, avis.value] = await Promise.all([
        appelerServeur<PrestatairePublic>(`/api/prestataires/${id}`),
        appelerServeur<AvisPublic[]>(`/api/prestataires/${id}/avis`),
      ])
      nombreAffiches.value = AVIS_PAR_PAGE
    } catch (e) {
      erreur.value = messageErreur(e)
    }
  },
  { immediate: true },
)
// [Écrire à Karim] (RM-MESSAGERIE) : ouvre la conversation, ou la retrouve si elle existe déjà
const erreurEcrire = ref('')
async function ecrire() {
  if (!prestataire.value) return
  if (!compte.value) return routeur.push(versConnexion(route.fullPath))
  erreurEcrire.value = ''
  try {
    const conversation = await appelerServeur<{ id: number }>('/api/conversations', { prestataire_id: prestataire.value.id })
    routeur.push(`/messages/${conversation.id}`)
  } catch (e) {
    erreurEcrire.value = messageErreur(e) // ex. « Ce prestataire n'est pas joignable en ce moment. »
  }
}

// [Demander un devis] : seulement à un prestataire au SIRET vérifié (RM-DEVIS § « Sans annonces »)
const devisOuvert = ref(false)
const { afficherMessage } = useMessage()
function demanderDevis() {
  if (!compte.value) return routeur.push({ path: '/connexion', query: { retour: route.fullPath } })
  devisOuvert.value = true
}
function devisEnvoye() {
  devisOuvert.value = false
  afficherMessage(`Demande envoyée : ${prenom.value} vous répond par un devis.`)
  routeur.push('/devis')
}

// [Réserver] (réservation directe, validée par Raphael le 26/11/2026) : si un de ses métiers a un prix et un agenda
const reservable = computed(() => !!prestataire.value?.metiers.some((m) => m.reservable))
const reductions = computed(() => prestataire.value?.metiers.filter((m) => m.reduction) ?? [])
const reserverOuvert = ref(false)
function reserver() {
  if (!compte.value) return routeur.push({ path: '/connexion', query: { retour: route.fullPath } })
  reserverOuvert.value = true
}

// Arrivé par le lien « Invitez vos clients » du prestataire (?invitation=1, 11/12/2026)
const invite = computed(() => route.query.invitation === '1')
const monProfil = computed(() => !!prestataire.value && compte.value?.prestataire_id === prestataire.value.id)
// Retour à la page d'avant (ex. les résultats) ; ouverte directement par un lien : la recherche
// Un clic sur la note (les 3 chiffres du haut) descend en douceur jusqu'aux avis
function versAvis() {
  document.getElementById('avis')?.scrollIntoView({ behavior: 'smooth', block: 'start' })
}
function retour() {
  if (window.history.state?.back) routeur.back()
  else routeur.push('/trouver')
}
const prenom = computed(() => prestataire.value?.nom_affiche.replace(/^ZZTEST\s+/, '').split(/\s+/)[0] ?? '')

// Titre et résumé pour Google et pour l'aperçu d'un lien partagé (11/12/2026, RM-RECHERCHE.md « Référencement »).
// Ex. « Karim Benali, Électricien à Pessac | rafals » et « Électricien à Pessac. ★ 4,8 (12 avis). SIRET vérifié. … »
useReferencement(() => {
  const p = prestataire.value
  if (!p) return null
  const metier = p.metiers[0]?.nom ?? 'Prestataire'
  const note = p.nombre_avis ? ` ★ ${noteLisible(p.note ?? 0)} (${p.nombre_avis} avis).` : ''
  const adresse = `${window.location.origin}/prestataires/${p.id}`
  return {
    titre: `${p.nom_affiche}, ${metier} à ${p.ville} | rafals`,
    description: `${metier} à ${p.ville}.${note}${p.siret_verifie ? ' SIRET vérifié.' : ''} Réservez ou posez une question à ${prenom.value} sur rafals. ${p.presentation ?? ''}`,
    image: p.a_une_photo ? `/api/prestataires/${p.id}/photo` : undefined,
    donnees: {
      '@type': 'LocalBusiness',
      name: p.nom_affiche,
      url: adresse,
      ...(p.presentation ? { description: p.presentation } : {}),
      ...(p.a_une_photo ? { image: `${window.location.origin}/api/prestataires/${p.id}/photo` } : {}),
      address: { '@type': 'PostalAddress', addressLocality: p.ville, addressCountry: 'FR' },
      ...(p.metiers[0]?.prix_centimes ? { priceRange: `${euros(p.metiers[0].prix_centimes)} de l'heure` } : {}),
      ...(p.nombre_avis
        ? { aggregateRating: { '@type': 'AggregateRating', ratingValue: p.note, reviewCount: p.nombre_avis, bestRating: 5, worstRating: 1 } }
        : {}),
    },
  }
})
</script>

<template>
  <div class="page">
    <!-- Introuvable ou en pause : une phrase et deux boutons pour repartir (audit du 12/12/2026) -->
    <div v-if="erreur" class="carte vide">
      <h1 style="font-size: 24px">Cette page n’est pas disponible</h1>
      <p style="margin-top: 6px">{{ erreur }}</p>
      <div class="btns" style="margin-top: 14px; justify-content: center">
        <RouterLink class="btn btn-1" to="/trouver">Trouver un prestataire</RouterLink>
        <RouterLink class="btn btn-2" to="/">Accueil</RouterLink>
      </div>
    </div>

    <template v-if="prestataire">
      <div v-if="monProfil" class="pp-auteur"><AppIcone nom="moi" /><span>Voici votre page, telle que les clients la voient.</span><RouterLink to="/profil">Modifier</RouterLink></div>
      <div v-else-if="invite" class="pp-auteur">
        <AppIcone nom="envoyer" /><span>{{ prenom }} vous a envoyé sa page : réservez ou posez une question ici.<template v-if="!compte"> Créer un compte est gratuit.</template></span>
      </div>
      <a v-else href="#" class="retour" @click.prevent="retour"><AppIcone nom="retour" />Retour</a>

      <!-- La carte de la grande maquette : bande de couleur, photo posée dessus, nom, métiers, lieu, 3 chiffres, boutons -->
      <section class="carte pp" style="--c: var(--primaire)">
        <div class="pp-couv" aria-hidden="true" />
        <div class="pp-corps">
          <img v-if="prestataire.a_une_photo" class="pp-photo" :src="`/api/prestataires/${prestataire.id}/photo`" :alt="`Photo de ${prestataire.nom_affiche}`" />
          <span v-else class="pp-photo" :style="{ background: couleurDe(prestataire.nom_affiche) }">{{ prenom[0]?.toUpperCase() }}</span>
          <div class="pp-nom">
            <h1>{{ prestataire.nom_affiche }}</h1>
            <span v-if="prestataire.siret_verifie" class="puce p-ok"><AppIcone nom="bouclier" class="size-4" />SIRET vérifié</span>
            <!-- Sans SIRET vérifié : l'étiquette que la règle impose (RM-PRESTATAIRES, limites sans SIRET) -->
            <span v-else class="puce p-accent">Particulier, non professionnel</span>
          </div>
          <p v-if="prestataire.metiers.length" class="pp-metier">
            <b>{{ prestataire.metiers[0]?.nom }}</b><template v-if="prestataire.metiers.length > 1"> · aussi {{ prestataire.metiers.slice(1).map((m) => (m.prix_centimes ? `${m.nom} (${euros(m.prix_centimes)}/h)` : m.nom)).join(', ') }}</template>
          </p>
          <p class="doux"><AppIcone nom="lieu" /> {{ lieuPourUnClient(prestataire) }}</p>
          <!-- Lot 18.4 : ses réductions en cours, une pastille par métier -->
          <div v-if="reductions.length" class="flex flex-wrap justify-center gap-2">
            <span v-for="m in reductions" :key="m.id" class="puce p-ok"><AppIcone nom="pourcent" class="size-4" />{{ prestataire.metiers.length > 1 ? `${m.nom} : ` : '' }}{{ m.reduction }}</span>
          </div>
          <!-- 3 chiffres ; un clic sur la note descend jusqu'aux avis -->
          <div class="pp-chiffres">
            <button type="button" @click="versAvis">
              <b>{{ prestataire.nombre_avis ? `★ ${noteLisible(prestataire.note ?? 0)}` : 'Nouveau' }}</b><small>{{ prestataire.nombre_avis }} avis</small>
            </button>
            <span v-if="prestataire.metiers[0]?.prix_reduit_centimes && prestataire.metiers[0]?.prix_centimes">
              <b><s class="doux font-normal">{{ euros(prestataire.metiers[0].prix_centimes) }}</s> {{ euros(prestataire.metiers[0].prix_reduit_centimes) }}</b><small>de l’heure</small>
            </span>
            <span v-else-if="prestataire.metiers[0]?.prix_centimes"><b>{{ euros(prestataire.metiers[0].prix_centimes) }}</b><small>de l’heure</small></span>
            <span v-else-if="prestataire.photos.length"><b>{{ prestataire.photos.length }}</b><small>photo{{ prestataire.photos.length > 1 ? 's' : '' }}</small></span>
            <span v-if="prestataire.abonnes"><b>{{ prestataire.abonnes }}</b><small>abonné{{ prestataire.abonnes > 1 ? 's' : '' }}</small></span>
          </div>
          <template v-if="!monProfil">
            <div v-if="reservable" class="flex flex-col items-center gap-1.5">
              <PastilleReservation :immediat="prestataire.reservation_immediate" />
              <span class="doux petit">{{ phraseReservation(prestataire.reservation_immediate, prenom) }}</span>
            </div>
            <button v-if="reservable" type="button" class="btn btn-1 w-full max-w-[420px]" @click="reserver"><AppIcone nom="agenda" />Réserver</button>
            <p v-else class="doux petit">{{ prenom }} ne prend pas encore de réservation en ligne : écrivez-lui pour fixer un jour et un prix.</p>
            <div class="pp-btns">
              <button type="button" class="btn" :class="reservable ? 'btn-2' : 'btn-1'" @click="ecrire"><AppIcone nom="messages" />Poser une question à {{ prenom }}</button>
              <BoutonAbonnement :prestataire-id="prestataire.id" :nom="prestataire.nom_affiche" :abonne="prestataire.abonne" @change="Object.assign(prestataire, $event)" />
            </div>
            <div class="w-full max-w-[420px]">
              <AppBouton v-if="prestataire.siret_verifie" variante="secondaire" pleine-largeur @click="demanderDevis"><AppIcone nom="devis" />Demander un devis</AppBouton>
              <AppBouton v-else variante="verrouille" pleine-largeur :raison-verrou="VERROU_SIRET.devisClient">Demander un devis</AppBouton>
            </div>
            <AppAlerte v-if="erreurEcrire">{{ erreurEcrire }}</AppAlerte>
          </template>
        </div>
      </section>
      <PastillesComportement :pastilles="prestataire.pastilles" />

      <!-- Lot 19.15 : seulement ce que le prestataire a choisi d'afficher (« Paramètres › Mes coordonnées ») -->
      <section v-if="prestataire.telephone || prestataire.email" class="section">
        <h2>Contact</h2>
        <div class="carte flex flex-wrap gap-x-6 gap-y-2 p-[18px]">
          <a v-if="prestataire.telephone" :href="lienTelephone(prestataire.telephone)" class="lien-contact">
            <AppIcone nom="telephone" />{{ formaterTelephone(prestataire.telephone) }}
          </a>
          <a v-if="prestataire.email" :href="`mailto:${prestataire.email}`" class="lien-contact">
            <AppIcone nom="mail" />{{ prestataire.email }}
          </a>
        </div>
      </section>

      <section v-if="prestataire.presentation" class="section">
        <h2>À propos</h2>
        <div class="carte p-[18px]"><p class="pp-bio whitespace-pre-line">{{ prestataire.presentation }}</p></div>
      </section>

      <section v-if="prestataire.photos.length" class="section">
        <h2>Son travail en photos</h2>
        <div class="photos pp-photos">
          <a v-for="rang in prestataire.photos" :key="rang" class="ph" style="--c: var(--surface2)" :href="adressePhotoTravail(prestataire.id, rang)" target="_blank" rel="noopener">
            <img :src="adressePhotoTravail(prestataire.id, rang)" :alt="`Photo n° ${rang} du travail de ${prenom}`" loading="lazy" />
          </a>
        </div>
      </section>

      <section id="avis" class="section">
        <h2>Avis</h2>
        <div class="carte pp-avis p-[18px]">
          <div class="pp-note">
            <b>{{ prestataire.nombre_avis ? noteLisible(prestataire.note ?? 0) : '—' }}</b>
            <span class="etoile">{{ etoiles(prestataire.note ?? 0) }}</span>
            <small class="doux">{{ prestataire.nombre_avis }} avis</small>
          </div>
          <div class="pp-liste">
            <div v-for="a in avis.slice(0, nombreAffiches)" :key="a.id" class="avis"><AvisAffiche :avis="a" /></div>
            <p v-if="!avis.length" class="doux">Pas encore d'avis : seuls les clients qui ont eu un rendez-vous peuvent en laisser un.</p>
            <RouterLink v-if="avis.length && !compte" class="lien petit" :to="versConnexion(route.fullPath)">Connectez-vous pour répondre à un avis</RouterLink>
            <button v-if="avis.length > nombreAffiches" type="button" class="btn btn-2 btn-petit" @click="nombreAffiches += AVIS_PAR_PAGE">Voir plus d'avis</button>
          </div>
        </div>
      </section>
      <p class="pp-pied doux petit">
        <AppIcone nom="bouclier" /><span class="min-w-0 flex-1">{{ prestataire.telephone ? 'L’adresse exacte est donnée' : 'Le téléphone et l’adresse exacte sont donnés' }} après une réservation.</span>
        <BoutonSignaler v-if="!monProfil" :prestataire-id="prestataire.id" :nom-prestataire="prestataire.nom_affiche" />
      </p>
      <p v-if="compte && !monProfil && prestataire.metiers.some((m) => m.diplome_id)" class="pp-pied doux petit">
        <template v-for="m in prestataire.metiers" :key="m.id">
          <SignalerDiplome v-if="m.diplome_id" :diplome-id="m.diplome_id" :metier="m.nom" :nom-prestataire="prestataire.nom_affiche" />
        </template>
      </p>
      <FenetreDemandeDevis :prestataire="prestataire" :ouverte="devisOuvert" @fermer="devisOuvert = false" @envoyee="devisEnvoye" />
      <FenetreReserver v-if="reservable" :prestataire="prestataire" :prenom="prenom" :ouverte="reserverOuvert" @fermer="reserverOuvert = false" />
    </template>
    <AppChargement v-else-if="!erreur" taille="grand" />
  </div>
</template>
