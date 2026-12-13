<script setup lang="ts">
// Accueil (.doc/ihm/RM-ACCUEIL-IHM.md), identique à la grande maquette depuis le 10/11/2026.
// Visiteur et client : le bandeau vert (recherche et services), le prochain rendez-vous, « Près de chez vous ».
// Prestataire (12/12/2026) : sa journée d'abord (ses chiffres, son prochain rendez-vous), ce qui se demande autour de
// chez lui, puis un bandeau de recherche plus court ; ses concurrents ne sont plus mis en avant.
// Les demandes des clients sont dans l'onglet « Demandes » ; on publie la sienne par [Publier une demande].
import { computed, ref, watch } from 'vue'
import { appelerServeur, messageErreur } from '../api'
import AppChoixCommune from '../components/AppChoixCommune.vue'
import ChiffresActivite from '../components/prestataire/ChiffresActivite.vue'
import BandeauRecherche from '../components/recherche/BandeauRecherche.vue'
import CarteResultat from '../components/recherche/CarteResultat.vue'
import SouventDemande from '../components/recherche/SouventDemande.vue'
import AppAlerte from '../components/ui/AppAlerte.vue'
import AppBadge from '../components/ui/AppBadge.vue'
import AppEncart from '../components/ui/AppEncart.vue'
import AppHeureAutre from '../components/ui/AppHeureAutre.vue'
import AppSquelette from '../components/ui/AppSquelette.vue'
import AppVide from '../components/ui/AppVide.vue'
import { useCompte } from '../composables/useCompte'
import { trouverMaVille } from '../composables/useMaVille'
import { useMessage } from '../composables/useMessage'
import { PAGE_PAR_DEFAUT, useReferencement } from '../composables/useReferencement'
import type { ActiviteChiffree } from '../outils/activite'
import { monFuseau } from '../outils/dates'
import { VERS_INSCRIPTION_PRESTATAIRE, VERS_PROPOSER } from '../outils/inscription'
import type { CommuneVisible, ProfilPrestataire } from '../outils/prestataires'
import { type CarteResultat as Carte, type PageRubriques, retenirVille, villeRetenue } from '../outils/recherche'
import { type RendezVousVisible, aVenir, badgeRendezVous } from '../outils/rendez_vous'

// Titre et résumé généraux de rafals pour Google (11/12/2026, RM-RECHERCHE.md « Référencement »)
useReferencement(() => PAGE_PAR_DEFAUT)
const { compte, chargementFait, renvoyerLienVerification } = useCompte()
const { afficherMessage } = useMessage()
const estPrestataire = computed(() => !!compte.value?.prestataire_id)

const chiffres = ref<ActiviteChiffree | null>(null)
const prochain = ref<RendezVousVisible | null>(null)
// Tant que le serveur n'a pas répondu : un squelette, jamais « Aucun rendez-vous » (12/12/2026)
const rendezVousLus = ref(false)
const ville = ref<CommuneVisible | null>(villeRetenue())
const villeChoisie = ref<CommuneVisible | null>(null)
const proches = ref<Carte[]>([])
const prochesLus = ref(false)
const mesMetiers = ref<number[]>([])
const erreur = ref('')

watch(
  [compte, chargementFait],
  async () => {
    const c = compte.value
    if (!chargementFait.value && !c) return
    chiffres.value = null
    prochain.value = null
    rendezVousLus.value = false
    mesMetiers.value = []
    if (c) {
      appelerServeur<ActiviteChiffree>('/api/moi/activite').then((r) => (chiffres.value = r)).catch(() => {})
      appelerServeur<RendezVousVisible[]>(c.prestataire_id ? '/api/moi/prestataire/rendez-vous' : '/api/moi/rendez-vous')
        .then((liste) => (prochain.value = liste.filter((r) => aVenir(r)).sort((a, b) => a.debut.localeCompare(b.debut))[0] ?? null))
        .catch(() => {})
        .finally(() => (rendezVousLus.value = true))
      // Lot 18.6 : ses métiers, pour « Ce qui se demande autour de … »
      if (c.prestataire_id) {
        appelerServeur<ProfilPrestataire>('/api/moi/prestataire')
          .then((p) => (mesMetiers.value = [p.metier_principal.id, ...p.metiers_secondaires.map((m) => m.id)]))
          .catch(() => {})
      }
    }
    ville.value = await trouverMaVille(c)
    if (!c?.prestataire_id) chargerProches()
  },
  { immediate: true },
)
async function chargerProches() {
  if (!ville.value) return
  erreur.value = ''
  try {
    const page = await appelerServeur<PageRubriques>(`/api/recherche/rubriques?commune_id=${ville.value.id}`)
    const vus = new Map<number, Carte>()
    for (const r of page.rubriques) for (const carte of r.resultats) if (!vus.has(carte.prestataire_id)) vus.set(carte.prestataire_id, carte)
    proches.value = [...vus.values()].sort((a, b) => a.distance_km - b.distance_km).slice(0, 3)
  } catch (e) {
    erreur.value = messageErreur(e)
  } finally {
    prochesLus.value = true
  }
}
// La ville se donne ici, sans quitter l'accueil ; « Trouver » la retrouve toute seule
watch(villeChoisie, (c) => {
  if (!c) return
  retenirVille(c)
  ville.value = c
  villeChoisie.value = null
  prochesLus.value = false
  chargerProches()
})

// « 14 h », « Jeudi 12 novembre · Pessac »
const PARIS = () => ({ timeZone: monFuseau() }) // mon heure (lot 18.5)
const heureCourte = (iso: string) => {
  const [h, m] = new Date(iso).toLocaleTimeString('fr-FR', { ...PARIS(), hour: '2-digit', minute: '2-digit' }).split(':')
  return `${Number(h)} h${m === '00' ? '' : ` ${m}`}`
}
const jourLong = (iso: string) => {
  const t = new Date(iso).toLocaleDateString('fr-FR', { ...PARIS(), weekday: 'long', day: 'numeric', month: 'long' })
  return t.charAt(0).toUpperCase() + t.slice(1)
}
// La ville d'une adresse « 12 rue des Lilas, 33600 Pessac » → « Pessac »
const villeDe = (adresse: string | null) => (adresse?.split(',').pop() ?? '').replace(/\d{5}/, '').trim()

async function renvoyerLien() {
  try {
    afficherMessage(await renvoyerLienVerification(compte.value?.email ?? ''))
  } catch (e) {
    afficherMessage(messageErreur(e), 'erreur')
  }
}
</script>

<template>
  <div class="page">
    <AppAlerte v-if="compte && !compte.email_verifie" etat="attente">
      Vérifiez votre adresse e-mail pour pouvoir réserver.
      <button type="button" class="btn btn-2 btn-petit" @click="renvoyerLien">Renvoyer le lien</button>
    </AppAlerte>

    <AppSquelette v-if="!chargementFait" forme="bloc" :nombre="1" hauteur="240px" />
    <div v-else-if="estPrestataire" class="tete">
      <h1>Bonjour {{ compte?.prenom }}</h1>
    </div>
    <BandeauRecherche
      v-else
      :bonjour="compte ? `Bonjour ${compte.prenom}` : undefined"
      titre="De quoi avez-vous besoin aujourd’hui ?"
      :texte="`Des prestataires de confiance ${ville ? `autour de ${ville.nom}` : 'près de chez vous'}, avec leurs vrais avis.`"
    />

    <section v-if="compte" class="section">
      <div class="section-titre">
        <h2>Prochain rendez-vous</h2>
        <RouterLink to="/mon-agenda" class="lien-tout">Tout voir</RouterLink>
      </div>
      <AppSquelette v-if="!rendezVousLus" forme="ligne" :nombre="1" etiquette="Chargement du prochain rendez-vous" />
      <RouterLink v-else-if="prochain" class="ligne" to="/mon-agenda">
        <span class="heure">{{ heureCourte(prochain.debut) }}</span>
        <div class="txt">
          <b>{{ prochain.titre }} {{ compte.prestataire_id ? 'chez' : 'avec' }} {{ prochain.autre.nom }}</b>
          <span>{{ jourLong(prochain.debut) }}<template v-if="villeDe(prochain.adresse)"> · {{ villeDe(prochain.adresse) }}</template></span>
          <AppHeureAutre :iso="prochain.debut" :fuseau="prochain.autre.fuseau" :avec="prochain.autre.nom" />
        </div>
        <span class="fin"><AppBadge :etat="badgeRendezVous(prochain).etat">{{ badgeRendezVous(prochain).texte }}</AppBadge></span>
      </RouterLink>
      <AppVide
        v-else
        titre="Aucun rendez-vous à venir"
        :bouton="compte.prestataire_id ? 'Voir les demandes' : 'Trouver un prestataire'"
        :vers="compte.prestataire_id ? '/demandes' : '/trouver'"
      />
    </section>

    <ChiffresActivite v-if="chiffres" :chiffres="chiffres" cacher-zeros />

    <section v-if="chargementFait && !estPrestataire" class="section">
      <div class="section-titre">
        <h2>Près de chez vous</h2>
        <RouterLink v-if="ville" to="/trouver" class="lien-tout">Tout voir</RouterLink>
      </div>
      <div v-if="!ville" class="carte form p-[18px]">
        <AppChoixCommune v-model="villeChoisie" etiquette="Votre ville" />
      </div>
      <AppAlerte v-else-if="erreur">{{ erreur }}</AppAlerte>
      <AppSquelette v-else-if="!prochesLus" forme="carte" :nombre="3" :empile="false" class="grille" etiquette="Chargement des prestataires" />
      <div v-else-if="proches.length" class="grille">
        <CarteResultat v-for="c in proches" :key="c.prestataire_id" :resultat="c" />
      </div>
      <AppVide
        v-else
        :titre="`Pas encore de prestataire autour de ${ville.nom}`"
        texte="Publiez votre demande : ceux qui s’inscrivent près de chez vous pourront y répondre."
        bouton="Publier une demande"
        vers="/demandes/nouvelle"
      />
    </section>

    <SouventDemande :ville="ville" :mes-metiers="mesMetiers" :prestataire="estPrestataire" />

    <BandeauRecherche v-if="estPrestataire" titre="Besoin d’un autre prestataire ?" court />

    <!-- Parcours « je suis prestataire » (11/12/2026, RM-ACCUEIL-IHM.md) : visiteur → inscription, client → formulaire -->
    <section v-if="chargementFait && !estPrestataire" class="section">
      <AppEncart titre="Vous êtes prestataire ?">
        <p>Ménage, jardinage, plomberie, coiffure, cours… Créez votre profil en quelques minutes : les clients autour de chez vous vous trouvent et réservent. Commencer est gratuit et sans commission.</p>
        <div><RouterLink class="btn btn-1" :to="compte ? VERS_PROPOSER : VERS_INSCRIPTION_PRESTATAIRE">Proposer mes services</RouterLink></div>
      </AppEncart>
    </section>
  </div>
</template>
