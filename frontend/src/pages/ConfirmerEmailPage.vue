<script setup lang="ts">
// Page ouverte par le lien envoyé à la nouvelle adresse (lot 19.8, .doc/ihm/RM-CONFIRMER-EMAIL-IHM.md).
// Comme « Vérifier mon adresse » : elle confirme toute seule à l'ouverture. Ex. → « votre adresse est maintenant julie@orange.fr ».
import { onMounted, ref } from 'vue'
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

onMounted(async () => {
  try {
    message.value = (await appelerServeur<{ message: string }>('/api/comptes/changer-email', { jeton: String(route.query.jeton ?? '') })).message
    etat.value = 'ok'
    await chargerCompte() // la nouvelle adresse s'affiche partout
  } catch (e) {
    message.value = messageErreur(e)
    etat.value = 'erreur'
  }
})
</script>

<template>
  <AppCarte v-if="etat === 'en-cours'" titre="Confirmation de votre nouvelle adresse…" />
  <AppCarte v-else-if="etat === 'ok'" titre="Adresse changée">
    <AppAlerte etat="ok">{{ message }}</AppAlerte>
    <AppBouton pleine-largeur @click="routeur.push(compte ? '/parametres#securite' : '/connexion')">
      {{ compte ? 'Retour aux paramètres' : 'Se connecter' }}
    </AppBouton>
  </AppCarte>
  <AppCarte v-else titre="Ce lien ne marche pas">
    <AppAlerte>{{ message }}</AppAlerte>
    <p class="doux">Refaites la demande dans « Paramètres › Sécurité › Adresse e-mail ».</p>
    <AppBouton pleine-largeur @click="routeur.push('/parametres#securite')">Aller aux paramètres</AppBouton>
  </AppCarte>
</template>
