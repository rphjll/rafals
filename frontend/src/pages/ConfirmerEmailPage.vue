<script setup lang="ts">
// Page ouverte par le lien envoyé à la nouvelle adresse (lot 19.8, .doc/ihm/RM-CONFIRMER-EMAIL-IHM.md).
// Comme « Vérifier mon adresse » : elle confirme toute seule à l'ouverture. Ex. → « votre adresse est maintenant julie@orange.fr ».
// Avec ?secours=1 (lot 19.9) : confirme l'adresse de secours. Ex. → « julie.m@gmail.com est votre adresse de secours ».
import { onMounted, ref } from 'vue'
import { versConnexion } from '../composables/useConnexionRequise'
import { useRoute, useRouter } from 'vue-router'
import { appelerServeur, messageErreur } from '../api'
import AppAlerte from '../components/ui/AppAlerte.vue'
import AppBouton from '../components/ui/AppBouton.vue'
import AppCarte from '../components/ui/AppCarte.vue'
import { useCompte } from '../composables/useCompte'

const route = useRoute()
const routeur = useRouter()
const { compte, chargerCompte } = useCompte()
const etat = ref<'en-cours' | 'ok' | 'erreur'>('en-cours')
const message = ref('')
const secours = route.query.secours === '1'

onMounted(async () => {
  try {
    const adresse = secours ? '/api/comptes/email-secours' : '/api/comptes/changer-email'
    message.value = (await appelerServeur<{ message: string }>(adresse, { jeton: String(route.query.jeton ?? '') })).message
    etat.value = 'ok'
    await chargerCompte() // la nouvelle adresse s'affiche partout
  } catch (e) {
    message.value = messageErreur(e)
    etat.value = 'erreur'
  }
})
</script>

<template>
  <AppCarte v-if="etat === 'en-cours'" titre="Confirmation de l'adresse…" />
  <AppCarte v-else-if="etat === 'ok'" :titre="secours ? 'Adresse de secours ajoutée' : 'Adresse changée'">
    <AppAlerte etat="ok">{{ message }}</AppAlerte>
    <AppBouton pleine-largeur @click="routeur.push(compte ? '/parametres' : versConnexion('/parametres'))">
      {{ compte ? 'Retour aux paramètres' : 'Se connecter' }}
    </AppBouton>
  </AppCarte>
  <AppCarte v-else titre="Ce lien ne marche pas">
    <AppAlerte>{{ message }}</AppAlerte>
    <p class="doux">Refaites la demande dans « Paramètres › Mon compte ».</p>
    <AppBouton pleine-largeur @click="routeur.push('/parametres')">Aller aux paramètres</AppBouton>
  </AppCarte>
</template>
