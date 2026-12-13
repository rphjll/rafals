<script setup lang="ts">
// « Mon profil » (.doc/ihm/RM-PROFIL-IHM.md) : depuis le 07/10/2026, une seule page réunit l'ancien « Mon profil »
// (la fiche du prestataire, RM-PROPOSER-IHM.md) et l'ancien « Mon compte » (RM-COMPTE-IHM.md).
// Façon Instagram depuis le 21/10/2026 : photo et chiffres en haut. Prestataire : onglets Photos · Mon activité ·
// Mon compte (FicheActivite). Client : ses chiffres, la carte « Proposer mes services », puis son compte.
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { appelerServeur } from '../api'
import AvatarPrestataire from '../components/prestataire/AvatarPrestataire.vue'
import FicheActivite from '../components/prestataire/FicheActivite.vue'
import FormulaireProfil from '../components/prestataire/FormulaireProfil.vue'
import InviterClients from '../components/prestataire/InviterClients.vue'
import MesDiplomes from '../components/prestataire/MesDiplomes.vue'
import EnteteProfil from '../components/profil/EnteteProfil.vue'
import LignesCompte from '../components/profil/LignesCompte.vue'
import AppAlerte from '../components/ui/AppAlerte.vue'
import AppBouton from '../components/ui/AppBouton.vue'
import AppCarte from '../components/ui/AppCarte.vue'
import AppEncart from '../components/ui/AppEncart.vue'
import AppIcone from '../components/ui/AppIcone.vue'
import { useCompte } from '../composables/useCompte'
import { versConnexion } from '../composables/useConnexionRequise'
import { useMessage } from '../composables/useMessage'
import { formaterDate } from '../outils/dates'
import { oublierEnvieDeProposer } from '../outils/inscription'
import type { ProfilPrestataire } from '../outils/prestataires'
import { chiffreAbonnements, chiffreOuTiret, compterAbonnements } from '../outils/profil'
import type { RendezVousVisible } from '../outils/rendez_vous'

const route = useRoute()
const routeur = useRouter()
const { compte, chargementFait, chargerCompte } = useCompte()
const { afficherMessage } = useMessage()
const profil = ref<ProfilPrestataire | null>(null)
const profilCharge = ref(false)
const enModification = ref(false)

async function chargerProfil() {
  if (!compte.value) return // pas (encore) connecté : la page attend
  if (compte.value.prestataire_id) profil.value = await appelerServeur<ProfilPrestataire>('/api/moi/prestataire').catch(() => null)
  else chargerChiffresClient()
  profilCharge.value = true
}
onMounted(chargerProfil)
watch(compte, chargerProfil)
// /profil?modifier=siret ([Ajouter mon SIRET] de Mon entreprise) : le formulaire s'ouvre, le SIRET déplié
watch(
  [() => route.query.modifier, profil],
  () => {
    if (route.query.modifier && profil.value && profil.value.statut !== 'arrete') enModification.value = true
  },
  { immediate: true },
)
function finModification() {
  enModification.value = false
  if (route.query.modifier) routeur.replace({ query: {} })
}

// ---------- Client : ses chiffres (rendez-vous, avis donnés, abonnements) ----------
const rendezVous = ref<RendezVousVisible[] | null>(null)
const abonnements = ref<number | null>(null)
async function chargerChiffresClient() {
  abonnements.value = await compterAbonnements()
  try {
    rendezVous.value = await appelerServeur<RendezVousVisible[]>('/api/moi/rendez-vous')
  } catch {
    rendezVous.value = null
  }
}
const chiffresClient = computed(() => [
  chiffreOuTiret(rendezVous.value?.filter((r) => r.statut === 'confirme').length ?? null, 'rendez-vous'),
  chiffreOuTiret(rendezVous.value?.filter((r) => r.avis && !r.avis.retire).length ?? null, 'avis donné'),
  chiffreAbonnements(abonnements.value),
])
const lignesClient = ref<InstanceType<typeof LignesCompte> | null>(null)

// Client : le formulaire « Proposer mes services » s'ouvre tout seul quand on arrive par ce bouton
// (/profil?proposer=1) ou de « Créer mon auto-entreprise » (/profil?siret=91234567800017)
// Ses métiers sans prix de l'heure (rappel du 11/12/2026), ex. ['Plombier']
const metiersSansPrix = computed(() =>
  profil.value
    ? [profil.value.metier_principal, ...profil.value.metiers_secondaires].filter((m) => m.prix_centimes == null).map((m) => m.nom)
    : [],
)
const veutProposer = computed(() => 'proposer' in route.query || 'siret' in route.query)
const formulaireOuvert = ref(veutProposer.value)
// Moins de 16 ans (11/12/2026) : le bouton reste, mais il montre le message qui bloque au lieu du formulaire
const tropJeune = computed(() => !!compte.value?.proposer_possible_le)
watch(veutProposer, (oui) => oui && (formulaireOuvert.value = true))

async function enregistre(nouveau: ProfilPrestataire) {
  const creation = profil.value === null
  profil.value = nouveau
  finModification()
  afficherMessage(creation ? 'Votre profil de prestataire est créé.' : 'Profil enregistré.')
  if (creation) {
    oublierEnvieDeProposer() // parcours « je suis prestataire » fini (outils/inscription.ts)
    await chargerCompte() // le menu n'affiche plus « Proposer mes services »
  }
}
</script>

<template>
  <AppCarte v-if="chargementFait && !compte" titre="Mon profil" intro="Connectez-vous pour voir votre profil ou proposer vos services.">
    <AppBouton pleine-largeur @click="routeur.push(versConnexion(route.fullPath))">Se connecter</AppBouton>
    <AppBouton variante="secondaire" pleine-largeur @click="routeur.push('/inscription')">Créer mon compte</AppBouton>
  </AppCarte>

  <div v-else-if="compte && profilCharge" class="page">
    <!-- Prestataire : son profil façon Instagram (ou le formulaire pour le modifier) -->
    <template v-if="profil">
      <FormulaireProfil v-if="enModification" :existant="profil" @enregistre="enregistre" @annuler="finModification" />
      <FicheActivite v-else :profil="profil" @maj="(p) => (profil = p)" @modifier="enModification = true">
        <template #compte><LignesCompte :compte="compte" prestataire /></template>
      </FicheActivite>
      <!-- 11/12/2026 : rappels (Raphael, « 4 oui ») : sans horaires, absent de Trouver ; sans prix, le client propose le sien -->
      <AppEncart v-if="!enModification && profil.metiers_sans_horaires.length" titre="Ajoutez vos horaires">
        <p class="text-[14px]">
          Sans horaires dans votre agenda, les clients ne vous voient pas dans « Trouver » pour :
          <strong>{{ profil.metiers_sans_horaires.map((m) => m.nom).join(', ') }}</strong>.
        </p>
        <AppBouton @click="routeur.push('/mon-agenda')">Ouvrir mon agenda</AppBouton>
      </AppEncart>
      <p v-if="!enModification && metiersSansPrix.length" class="px-1 text-[13px] text-texte-doux">
        Pas de prix de l'heure pour {{ metiersSansPrix.join(', ') }} : les clients vous proposent leur prix, vous l'acceptez,
        le refusez ou proposez le vôtre.
      </p>
      <!-- 11/12/2026 : envoyer sa page à ses clients habituels (seulement si elle est visible) -->
      <InviterClients v-if="!enModification && profil.statut === 'actif'" :prestataire-id="profil.id" :prenom="compte.prenom" />
      <MesDiplomes v-if="!enModification" :key="profil.metiers_secondaires.length" />
      <RouterLink v-if="!enModification" class="retour" :to="`/prestataires/${profil.id}`" style="margin: 0 auto">Voir ma page publique <AppIcone nom="suite" /></RouterLink>
    </template>

    <!-- Client : ses chiffres, de quoi devenir prestataire, puis son compte -->
    <section v-else class="carte insta">
      <EnteteProfil :nom="`${compte.prenom} ${compte.nom}`" :chiffres="chiffresClient">
        <template #photo>
          <AvatarPrestataire :id="0" :nom="`${compte.prenom} ${compte.nom}`" :a-une-photo="false" taille="grande" />
        </template>
        <p class="text-[14px] text-texte-doux">{{ compte.email }}</p>
        <template #boutons>
          <AppBouton @click="lignesClient?.ouvrir('Mes informations')">Modifier mes informations</AppBouton>
        </template>
      </EnteteProfil>

      <AppEncart titre="Proposer mes services">
        <AppAlerte v-if="!compte.email_verifie" etat="attente">
          Vérifiez d'abord votre adresse e-mail (lien reçu par e-mail), puis revenez proposer vos services.
        </AppAlerte>
        <AppAlerte v-else-if="formulaireOuvert && tropJeune">
          Il faut avoir au moins 16 ans pour proposer vos services sur rafals : vous pourrez le faire à partir du
          {{ formaterDate(compte.proposer_possible_le ?? '') }}. La date de naissance d'un compte ne peut pas être changée : si la
          vôtre est fausse, il faut créer un nouveau compte.
        </AppAlerte>
        <AppAlerte v-else-if="!compte.peut_reserver_ou_publier && !tropJeune" etat="attente">
          Il faut d'abord que l'accord de tes parents soit accepté (ligne « Accord de tes parents », plus bas).
        </AppAlerte>
        <template v-else-if="formulaireOuvert">
          <p>Créez votre profil de prestataire : les clients vous trouveront dès qu'il sera rempli.</p>
          <FormulaireProfil @enregistre="enregistre" />
          <p class="text-[14px]">
            Pas encore d'entreprise ?
            <AppBouton variante="secondaire" @click="routeur.push('/creer-mon-auto-entreprise')">Créer mon auto-entreprise</AppBouton>
          </p>
        </template>
        <template v-else>
          <p>Vous faites du ménage, du jardinage, de la plomberie… ? Créez votre profil de prestataire.</p>
          <div><AppBouton @click="formulaireOuvert = true">Proposer mes services</AppBouton></div>
        </template>
      </AppEncart>

      <h2 class="h-sec">Mon compte</h2>
      <LignesCompte ref="lignesClient" :compte="compte" :prestataire="false" />
    </section>
  </div>
</template>
