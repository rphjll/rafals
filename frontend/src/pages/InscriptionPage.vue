<script setup lang="ts">
// Inscription (.doc/ihm/RM-INSCRIPTION-IHM.md). Règles : RM-COMPTES.md.
// Parcours prestataire (11/12/2026) : /inscription?pour=prestataire (bouton [Proposer mes services] de l'accueil).
// Ex. Léa, coiffeuse : « Étape 1 sur 2 : votre compte » → lien du mail → « Créer mon profil de prestataire ».
import { computed, reactive, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { appelerServeur, messageErreur } from '../api'
import AppAlerte from '../components/ui/AppAlerte.vue'
import AppBouton from '../components/ui/AppBouton.vue'
import AppCarte from '../components/ui/AppCarte.vue'
import AppChamp from '../components/ui/AppChamp.vue'
import AppSeparateur from '../components/ui/AppSeparateur.vue'
import { useCompte } from '../composables/useCompte'
import { versConnexion } from '../composables/useConnexionRequise'
import { useMessage } from '../composables/useMessage'
import { useReferencement } from '../composables/useReferencement'
import { VERS_PROPOSER, retenirEnvieDeProposer } from '../outils/inscription'

const route = useRoute()
const routeur = useRouter()
useReferencement(() => ({
  titre: 'Créer mon compte | rafals',
  description: 'Créez votre compte rafals, gratuitement : pour réserver un prestataire près de chez vous, ou pour proposer vos services.',
}))
const { afficherMessage } = useMessage()
const { compte, chargerCompte, renvoyerLienVerification } = useCompte()
const prestataire = computed(() => route.query.pour === 'prestataire')
// Venu d'une page précise (ex. un prestataire à réserver) : on y revient après l'inscription
const retour = typeof route.query.retour === 'string' && /^\/(?!\/)/.test(route.query.retour) ? route.query.retour : '/'
const formulaire = reactive({ prenom: '', nom: '', email: '', telephone: '', date_naissance: '', mot_de_passe: '' })
const erreur = ref('')
const envoiEnCours = ref(false)
const adresseInscrite = ref('')

// Déjà connecté et venu pour proposer ses services : directement au formulaire
watch(
  compte,
  (c) => {
    if (c && prestataire.value && !adresseInscrite.value) routeur.replace(c.prestataire_id ? '/profil' : VERS_PROPOSER)
  },
  { immediate: true },
)

async function creerCompte() {
  erreur.value = ''
  envoiEnCours.value = true
  try {
    const cree = await appelerServeur<{ email: string }>('/api/comptes', formulaire)
    if (prestataire.value) retenirEnvieDeProposer()
    adresseInscrite.value = cree.email
    chargerCompte() // le serveur connecte tout de suite : l'en-tête montre le prénom
  } catch (e) {
    erreur.value = messageErreur(e)
  } finally {
    envoiEnCours.value = false
  }
}

// [J'ai cliqué sur le lien] : la personne est déjà connectée, plus besoin de retaper son mot de passe
async function continuer() {
  await chargerCompte()
  routeur.push(prestataire.value ? VERS_PROPOSER : retour)
}

async function renvoyerLien() {
  try {
    afficherMessage(await renvoyerLienVerification(adresseInscrite.value))
  } catch (e) {
    afficherMessage(messageErreur(e), 'erreur')
  }
}
</script>

<template>
  <AppCarte v-if="adresseInscrite" titre="Regardez vos e-mails">
    <p>
      Un lien vient d'être envoyé à <b>{{ adresseInscrite }}</b>. Ouvrez-le pour finir votre inscription (il est
      valable 24 heures).
    </p>
    <p v-if="prestataire">Ensuite, il ne restera que votre profil de prestataire : votre métier, votre ville et une photo.</p>
    <AppAlerte etat="attente">
      Tant que votre adresse n'est pas vérifiée, vous ne pouvez pas réserver, publier ni proposer vos services.
    </AppAlerte>
    <AppBouton pleine-largeur @click="continuer">J'ai cliqué sur le lien : continuer</AppBouton>
    <AppBouton variante="secondaire" pleine-largeur @click="renvoyerLien">Je n'ai rien reçu : renvoyer le lien</AppBouton>
  </AppCarte>

  <AppCarte
    v-else
    :titre="prestataire ? 'Proposer mes services' : 'Créer mon compte'"
    :intro="
      prestataire
        ? 'Étape 1 sur 2 : votre compte. Étape 2 : votre profil de prestataire. C’est gratuit.'
        : 'Pour réserver un prestataire, ou proposer vos services.'
    "
  >
    <form class="flex flex-col gap-4" @submit.prevent="creerCompte">
      <div class="grid gap-3 sm:grid-cols-2">
        <AppChamp v-model="formulaire.prenom" etiquette="Prénom" obligatoire autocomplete="given-name" />
        <AppChamp v-model="formulaire.nom" etiquette="Nom" obligatoire autocomplete="family-name" />
      </div>
      <AppChamp v-model="formulaire.email" etiquette="Adresse e-mail" type="email" obligatoire autocomplete="email" />
      <AppChamp
        v-model="formulaire.telephone"
        etiquette="Téléphone"
        type="tel"
        obligatoire
        autocomplete="tel"
        :aide="prestataire ? 'Donné à vos clients seulement après une réservation.' : 'Visible seulement des prestataires chez qui vous réservez.'"
      />
      <AppChamp
        v-model="formulaire.date_naissance"
        etiquette="Date de naissance"
        type="date"
        obligatoire
        autocomplete="bday"
        :aide="
          prestataire
            ? 'Il faut avoir au moins 16 ans pour proposer vos services. Elle ne pourra plus être changée.'
            : 'Elle ne pourra plus être changée.'
        "
      />
      <AppChamp
        v-model="formulaire.mot_de_passe"
        etiquette="Mot de passe"
        type="password"
        obligatoire
        autocomplete="new-password"
        aide="Au moins 6 caractères. Évitez un mot simple ou votre prénom : mélangez lettres et chiffres."
      />
      <AppAlerte v-if="erreur">{{ erreur }}</AppAlerte>
      <AppBouton type="submit" pleine-largeur :occupe="envoiEnCours">{{ prestataire ? 'Créer mon compte et continuer' : 'Créer mon compte' }}</AppBouton>
    </form>
    <AppSeparateur>déjà inscrit ?</AppSeparateur>
    <AppBouton variante="secondaire" pleine-largeur @click="routeur.push(prestataire ? versConnexion(VERS_PROPOSER) : versConnexion(retour))">
      Se connecter
    </AppBouton>
  </AppCarte>
</template>
