<script setup lang="ts">
// Pastille « Appareils connectés » en haut de page (lot 19.7, décision de Raphael du 03/12/2026 ; RM-ENTETE-IHM.md) :
// le nombre d'appareils où le compte est connecté ; au clic, la liste et [Déconnecter] pour chacun. Pas de grande page.
// Ex. « 📱 2 » → « Chrome sur Android · depuis le 01/12/2026 à 9 h 12 (cet appareil) » et « Edge sur Windows ».
// Depuis le 08/12/2026 (Raphael) : l'icône de la pastille est l'appareil qu'on utilise (mobile, tablette, ordinateur),
// et chaque ligne de la liste a celle de son appareil.
import { ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { appelerServeur, messageErreur } from '../../api'
import { useCompte } from '../../composables/useCompte'
import { useMessage } from '../../composables/useMessage'
import { appareilActuel, ICONE_APPAREIL, type TypeAppareil } from '../../outils/appareils'
import { formaterDateHeure } from '../../outils/dates'
import AppBouton from '../ui/AppBouton.vue'
import AppFenetre from '../ui/AppFenetre.vue'
import AppIcone from '../ui/AppIcone.vue'

interface Appareil {
  id: number
  appareil: TypeAppareil
  navigateur: string
  connecte_le: string
  actuel: boolean
}

const { compte, seDeconnecter } = useCompte()
const { afficherMessage } = useMessage()
const routeur = useRouter()
const appareils = ref<Appareil[]>([])
const ouverte = ref(false)
const enCours = ref<number | null>(null)
const ici = ICONE_APPAREIL[appareilActuel()]

async function charger() {
  if (!compte.value) {
    appareils.value = []
    return
  }
  try {
    appareils.value = await appelerServeur<Appareil[]>('/api/appareils-connectes')
  } catch {
    appareils.value = [] // la pastille n'est qu'une aide : une panne ne gêne pas la page
  }
}
watch(compte, charger, { immediate: true })

async function ouvrir() {
  ouverte.value = true
  await charger()
}

async function deconnecter(a: Appareil) {
  enCours.value = a.id
  try {
    if (a.actuel) {
      // Cet appareil-ci : c'est une déconnexion ordinaire (on revient à la page de connexion)
      ouverte.value = false
      await seDeconnecter()
      afficherMessage('Vous êtes déconnecté.')
      routeur.push('/connexion')
      return
    }
    await appelerServeur(`/api/appareils-connectes/${a.id}/deconnecter`, {})
    afficherMessage(`${a.navigateur} est déconnecté.`)
    await charger()
  } catch (erreur) {
    afficherMessage(messageErreur(erreur), 'erreur')
  } finally {
    enCours.value = null
  }
}
</script>

<template>
  <button
    v-if="compte && appareils.length"
    type="button"
    class="pastille-appareils"
    :aria-label="`Appareils connectés : ${appareils.length}`"
    title="Appareils connectés"
    @click="ouvrir"
  >
    <AppIcone :nom="ici" class="size-4" />{{ appareils.length }}
  </button>
  <AppFenetre :ouverte="ouverte" titre="Appareils connectés" @fermer="ouverte = false">
    <ul class="flex flex-col gap-3">
      <li v-for="a in appareils" :key="a.id" class="flex flex-wrap items-center gap-3">
        <AppIcone :nom="a.actuel ? ici : ICONE_APPAREIL[a.appareil] ?? 'ordinateur'" />
        <div class="min-w-0 flex-1">
          <b>{{ a.navigateur }}</b><span v-if="a.actuel" class="text-texte-doux"> (cet appareil)</span>
          <div class="text-sm text-texte-doux">Connecté depuis le {{ formaterDateHeure(a.connecte_le) }}</div>
        </div>
        <AppBouton variante="secondaire" petit :occupe="enCours === a.id" @click="deconnecter(a)">Déconnecter</AppBouton>
      </li>
    </ul>
  </AppFenetre>
</template>
