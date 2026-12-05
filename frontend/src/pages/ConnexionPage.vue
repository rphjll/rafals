<script setup lang="ts">
// Connexion (.doc/ihm/RM-CONNEXION-IHM.md). Règles : RM-COMPTES.md.
// Lot 19.8 : sur un appareil nouveau, une 2e étape demande le code à 6 chiffres reçu par e-mail.
// Ex. Julie sur l'ordinateur d'un ami → « Code envoyé à j•••@gmail.com » → elle tape 482913 → connectée.
import { nextTick, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { messageErreur } from '../api'
import AppAlerte from '../components/ui/AppAlerte.vue'
import AppBouton from '../components/ui/AppBouton.vue'
import AppCarte from '../components/ui/AppCarte.vue'
import AppChamp from '../components/ui/AppChamp.vue'
import AppSeparateur from '../components/ui/AppSeparateur.vue'
import { useCompte, type CodeDemande } from '../composables/useCompte'
import { useMessage } from '../composables/useMessage'

const route = useRoute()
const routeur = useRouter()
// Retour à la page d'avant (ex. la page d'un prestataire : /connexion?retour=/prestataires/12) ; seulement une page de rafals
const retour = typeof route.query.retour === 'string' && /^\/(?!\/)/.test(route.query.retour) ? route.query.retour : '/'
const { seConnecter, confirmerCode, compte } = useCompte()
const { afficherMessage } = useMessage()
const email = ref('')
const motDePasse = ref('')
const code = ref('')
const demande = ref<CodeDemande | null>(null)
const erreur = ref('')
const envoiEnCours = ref(false)

function bienvenue() {
  afficherMessage(`Bonjour ${compte.value?.prenom} !`)
  routeur.push(retour)
}

async function connexion() {
  erreur.value = ''
  envoiEnCours.value = true
  try {
    demande.value = await seConnecter(email.value, motDePasse.value)
    if (!demande.value) return bienvenue()
    code.value = ''
    await nextTick()
    document.querySelector<HTMLInputElement>('#etape-code input')?.focus()
  } catch (e) {
    erreur.value = messageErreur(e)
  } finally {
    envoiEnCours.value = false
  }
}

async function validerCode() {
  if (!demande.value) return
  erreur.value = ''
  envoiEnCours.value = true
  try {
    await confirmerCode(demande.value.attente, code.value)
    bienvenue()
  } catch (e) {
    erreur.value = messageErreur(e)
  } finally {
    envoiEnCours.value = false
  }
}

// Le mot de passe est encore en mémoire : se reconnecter envoie un nouveau code (l'ancien ne sert plus)
async function nouveauCode() {
  await connexion()
  if (demande.value && !erreur.value) afficherMessage('Un nouveau code vient de partir.')
}

function autreCompte() {
  demande.value = null
  erreur.value = ''
  motDePasse.value = ''
}
</script>

<template>
  <AppCarte
    v-if="demande"
    id="etape-code"
    titre="Vérifions que c'est vous"
    :intro="`Cet appareil est nouveau pour votre compte : un code à 6 chiffres vient d'être envoyé à ${demande.email_masque}. Il est valable 10 minutes.`"
  >
    <form class="flex flex-col gap-4" @submit.prevent="validerCode">
      <AppChamp
        v-model="code"
        etiquette="Code reçu par e-mail"
        obligatoire
        autocomplete="one-time-code"
        inputmode="numeric"
        maxlength="7"
        aide="Ex. 482913. Pensez à regarder dans les courriers indésirables."
      />
      <AppAlerte v-if="erreur">{{ erreur }}</AppAlerte>
      <AppBouton type="submit" pleine-largeur :occupe="envoiEnCours">Valider</AppBouton>
    </form>
    <AppBouton variante="secondaire" pleine-largeur :occupe="envoiEnCours" @click="nouveauCode">Recevoir un nouveau code</AppBouton>
    <AppBouton variante="secondaire" pleine-largeur @click="autreCompte">Se connecter avec un autre compte</AppBouton>
  </AppCarte>
  <AppCarte v-else titre="Bon retour !" intro="Connectez-vous pour retrouver vos messages et rendez-vous.">
    <form class="flex flex-col gap-4" @submit.prevent="connexion">
      <AppChamp v-model="email" etiquette="Adresse mail" type="email" obligatoire autocomplete="email" />
      <AppChamp v-model="motDePasse" etiquette="Mot de passe" type="password" obligatoire autocomplete="current-password" />
      <AppAlerte v-if="erreur">{{ erreur }}</AppAlerte>
      <AppBouton type="submit" pleine-largeur :occupe="envoiEnCours">Se connecter</AppBouton>
    </form>
    <AppBouton variante="secondaire" pleine-largeur @click="routeur.push('/mot-de-passe-oublie')">Mot de passe oublié ?</AppBouton>
    <AppSeparateur>pas encore de compte ?</AppSeparateur>
    <AppBouton variante="secondaire" pleine-largeur @click="routeur.push('/inscription')">Créer mon compte</AppBouton>
  </AppCarte>
</template>
