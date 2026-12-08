<script setup lang="ts">
// « Paramètres › Mon compte » (lot 19.8, présenté en lignes courtes le 08/12/2026, .doc/ihm/RM-PARAMETRES-IHM.md ; RM-COMPTES.md) :
// - code par e-mail sur un appareil nouveau (activé par défaut ; le couper demande le mot de passe) ;
// - [Changer mon mot de passe] : les autres appareils sont déconnectés, celui-ci reste connecté ;
// - [Changer mon adresse e-mail] : lien envoyé à la nouvelle adresse, rien ne change avant le clic.
import { computed, ref } from 'vue'
import { appelerServeur, messageErreur } from '../../api'
import { useCompte, type CompteVisible } from '../../composables/useCompte'
import { useMessage } from '../../composables/useMessage'
import AppAlerte from '../ui/AppAlerte.vue'
import AppBouton from '../ui/AppBouton.vue'
import AppChamp from '../ui/AppChamp.vue'
import AppFenetre from '../ui/AppFenetre.vue'
import AppIcone from '../ui/AppIcone.vue'
import AppInterrupteur from '../ui/AppInterrupteur.vue'

type Fenetre = 'couper' | 'mot-de-passe' | 'email' | null

const { compte } = useCompte()
const { afficherMessage } = useMessage()
const fenetre = ref<Fenetre>(null)
const motDePasse = ref('')
const nouveau = ref('')
const nouvelEmail = ref('')
const erreur = ref('')
const enCours = ref(false)
const titres: Record<Exclude<Fenetre, null>, string> = {
  couper: 'Couper le code sur un nouvel appareil ?',
  'mot-de-passe': 'Changer mon mot de passe',
  email: 'Changer mon adresse e-mail',
}
const titre = computed(() => (fenetre.value ? titres[fenetre.value] : ''))

function ouvrir(quoi: Exclude<Fenetre, null>) {
  motDePasse.value = nouveau.value = nouvelEmail.value = erreur.value = ''
  fenetre.value = quoi
}

async function envoyer(action: () => Promise<string>) {
  erreur.value = ''
  enCours.value = true
  try {
    afficherMessage(await action())
    fenetre.value = null
  } catch (e) {
    erreur.value = messageErreur(e)
  } finally {
    enCours.value = false
  }
}

async function regler(active: boolean, mot_de_passe?: string): Promise<string> {
  compte.value = await appelerServeur<CompteVisible>('/api/moi/double-authentification', { active, mot_de_passe })
  return active ? 'Code par e-mail activé.' : 'Code par e-mail coupé.'
}

// L'activer : tout de suite. Le couper : seulement après le mot de passe, dans la fenêtre.
function changerInterrupteur(active: boolean) {
  if (!active) return ouvrir('couper')
  envoyer(() => regler(true))
}

function valider() {
  if (fenetre.value === 'couper') return envoyer(() => regler(false, motDePasse.value))
  if (fenetre.value === 'mot-de-passe')
    return envoyer(async () =>
      (await appelerServeur<{ message: string }>('/api/moi/mot-de-passe', { actuel: motDePasse.value, nouveau: nouveau.value })).message,
    )
  return envoyer(async () =>
    (await appelerServeur<{ message: string }>('/api/moi/email', { mot_de_passe: motDePasse.value, nouvel_email: nouvelEmail.value })).message,
  )
}
</script>

<template>
  <section v-if="compte" id="securite" class="section">
    <!-- Une ligne courte par réglage (08/12/2026) ; les explications longues sont dans les fenêtres -->
    <div class="carte py-1 px-[18px]">
      <div class="ligne-reglage">
        <span class="ico-rond"><AppIcone nom="messages" /></span>
        <div class="txt"><b>Adresse e-mail</b><span>{{ compte.email }}</span></div>
        <AppBouton variante="secondaire" petit @click="ouvrir('email')">Changer</AppBouton>
      </div>
      <div class="ligne-reglage">
        <span class="ico-rond"><AppIcone nom="bouclier" /></span>
        <div class="txt"><b>Mot de passe</b><span>••••••••</span></div>
        <AppBouton variante="secondaire" petit @click="ouvrir('mot-de-passe')">Changer</AppBouton>
      </div>
      <div class="ligne-reglage">
        <span class="ico-rond"><AppIcone nom="telephone" /></span>
        <div class="txt"><b>Code sur un nouvel appareil</b><span>Un code par e-mail avant d'ouvrir votre compte</span></div>
        <AppInterrupteur
          :model-value="compte.double_authentification"
          etiquette="Code par e-mail sur un appareil nouveau"
          @update:model-value="changerInterrupteur"
        />
      </div>
    </div>

    <AppFenetre :ouverte="fenetre !== null" :titre="titre" @fermer="fenetre = null">
      <form class="flex flex-col gap-4" @submit.prevent="valider">
        <p v-if="fenetre === 'mot-de-passe'" class="doux">Vos autres appareils devront se reconnecter ; celui-ci reste connecté.</p>
        <p v-if="fenetre === 'couper'" class="doux">
          Sans ce code, quelqu'un qui connaît votre mot de passe peut ouvrir votre compte depuis n'importe où. Vous recevrez seulement un e-mail.
        </p>
        <AppChamp
          v-model="motDePasse"
          :etiquette="fenetre === 'mot-de-passe' ? 'Mot de passe actuel' : 'Votre mot de passe'"
          type="password"
          obligatoire
          autocomplete="current-password"
        />
        <AppChamp
          v-if="fenetre === 'mot-de-passe'"
          v-model="nouveau"
          etiquette="Nouveau mot de passe"
          type="password"
          obligatoire
          autocomplete="new-password"
          aide="Au moins 6 caractères."
        />
        <AppChamp
          v-if="fenetre === 'email'"
          v-model="nouvelEmail"
          etiquette="Nouvelle adresse e-mail"
          type="email"
          obligatoire
          autocomplete="email"
          aide="Un lien de confirmation y sera envoyé ; votre adresse actuelle sera prévenue."
        />
        <AppAlerte v-if="erreur">{{ erreur }}</AppAlerte>
        <AppBouton type="submit" pleine-largeur :occupe="enCours">{{ fenetre === 'couper' ? 'Couper le code' : 'Valider' }}</AppBouton>
      </form>
    </AppFenetre>
  </section>
</template>
