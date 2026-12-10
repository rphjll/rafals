<script setup lang="ts">
// « Mon activité » : la question posée une seule fois à une société (SARL, SAS…) reconnue par l'État (10/12/2026).
// Oui : ses prochains devis et factures montrent HT, TVA et TTC. Non : « TVA non applicable, art. 293 B du CGI ».
// Pas de barre du seuil de TVA pour une société (seulement pour une auto-entreprise). Règles : RM-PRESTATAIRES.md § « Société ou auto-entreprise ».
import { ref } from 'vue'
import { appelerServeur, messageErreur } from '../../api'
import { useMessage } from '../../composables/useMessage'
import AppBouton from '../ui/AppBouton.vue'

const emit = defineEmits<{ maj: [] }>()
const { afficherMessage } = useMessage()
const envoi = ref<boolean | null>(null)

async function repondre(factureTva: boolean) {
  if (envoi.value !== null) return // une réponse part déjà : pas de deuxième envoi
  envoi.value = factureTva
  try {
    await appelerServeur('/api/moi/prestataire/tva', { facture_tva: factureTva })
    afficherMessage(factureTva ? 'C’est noté : vos devis et factures indiqueront la TVA.' : 'C’est noté : pas de TVA sur vos devis et factures.')
    emit('maj')
  } catch (e) {
    afficherMessage(messageErreur(e), 'erreur')
  } finally {
    envoi.value = null
  }
}
</script>

<template>
  <section class="carte qt" aria-labelledby="question-tva">
    <h2 id="question-tva">Votre société facture-t-elle la TVA ?</h2>
    <p class="doux">
      rafals a reconnu une société avec votre SIRET. Vos devis et factures doivent le dire, dès le premier.
      En cas de doute, demandez à votre comptable.
    </p>
    <ul class="doux petit">
      <li><b>Oui</b> : ex. 100,00 € HT + 20,00 € de TVA = 120,00 € TTC.</li>
      <li><b>Non</b> : ex. 100,00 €, avec « TVA non applicable, art. 293 B du CGI ».</li>
    </ul>
    <div class="btns">
      <AppBouton :occupe="envoi === true" @click="repondre(true)">Oui, je facture la TVA</AppBouton>
      <AppBouton variante="secondaire" :occupe="envoi === false" @click="repondre(false)">Non, pas de TVA</AppBouton>
    </div>
  </section>
</template>

<style scoped>
.qt { display: flex; flex-direction: column; gap: 10px; border-color: var(--accent); }
.qt h2 { font-family: var(--police-titre); font-size: 20px; font-weight: 800; }
.qt ul { margin: 0; padding-left: 18px; display: flex; flex-direction: column; gap: 2px; }
</style>
