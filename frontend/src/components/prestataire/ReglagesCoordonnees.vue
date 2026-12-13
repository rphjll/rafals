<script setup lang="ts">
// « Paramètres › Mes coordonnées » (prestataire seulement ; lot 19.15 ; .doc/ihm/RM-PARAMETRES-IHM.md ;
// RM-PRESTATAIRES.md § « Coordonnées publiques du prestataire ») : rien n'est affiché sans son accord.
// Ex. Karim active « Téléphone » et laisse « E-mail » coupé → sa page montre « 06 12 34 56 78 », pas son e-mail.
import { onMounted, ref } from 'vue'
import { appelerServeur, messageErreur } from '../../api'
import { useMessage } from '../../composables/useMessage'
import { formaterTelephone } from '../../outils/telephone'
import AppIcone from '../ui/AppIcone.vue'
import AppInterrupteur from '../ui/AppInterrupteur.vue'

interface Coordonnees {
  telephone: boolean
  email: boolean
  numero: string | null
  adresse: string
}

const { afficherMessage } = useMessage()
const reglage = ref<Coordonnees | null>(null)

onMounted(async () => {
  try {
    reglage.value = await appelerServeur<Coordonnees>('/api/moi/prestataire/coordonnees')
  } catch (e) {
    afficherMessage(messageErreur(e), 'erreur')
  }
})

// Effet immédiat, sans bouton « Enregistrer » (comme les autres interrupteurs de « Paramètres »)
async function changer(quoi: 'telephone' | 'email', valeur: boolean) {
  if (!reglage.value) return
  try {
    reglage.value = await appelerServeur<Coordonnees>('/api/moi/prestataire/coordonnees', { ...reglage.value, [quoi]: valeur })
    const nom = quoi === 'telephone' ? 'Votre téléphone' : 'Votre e-mail'
    afficherMessage(valeur ? `${nom} est affiché sur votre page.` : `${nom} n'est plus affiché sur votre page.`)
  } catch (e) {
    afficherMessage(messageErreur(e), 'erreur')
  }
}
</script>

<template>
  <section v-if="reglage" class="section">
    <p class="doux petit">Ce que les clients voient sur votre page, en plus des messages. Rien n'est affiché sans votre accord.</p>
    <div class="carte py-1 px-[18px]">
      <div class="ligne-reglage">
        <span class="ico-rond"><AppIcone nom="telephone" /></span>
        <div class="txt">
          <b>Téléphone</b>
          <span v-if="reglage.numero">{{ formaterTelephone(reglage.numero) }}</span>
          <span v-else>Aucun numéro : ajoutez-le dans <RouterLink to="/profil?onglet=compte" class="underline">Mon profil</RouterLink></span>
        </div>
        <AppInterrupteur :model-value="reglage.telephone" etiquette="Afficher mon téléphone sur ma page"
          :desactive="!reglage.numero && !reglage.telephone" @update:model-value="(v) => changer('telephone', v)" />
      </div>
      <div class="ligne-reglage">
        <span class="ico-rond"><AppIcone nom="mail" /></span>
        <div class="txt"><b>E-mail</b><span>{{ reglage.adresse }}</span></div>
        <AppInterrupteur :model-value="reglage.email" etiquette="Afficher mon e-mail sur ma page"
          @update:model-value="(v) => changer('email', v)" />
      </div>
    </div>
  </section>
</template>
