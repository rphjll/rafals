<script setup lang="ts">
// Sous-onglet « Notifications » de « Messages » (lot 19.3, déplacé au lot 19.2 à la demande de Raphael ;
// .doc/ihm/RM-NOTIFICATIONS-IHM.md ; RM-NOTIFICATIONS.md § 2) : ce que rafals annonce.
// Non lues en gras et en premier ; un clic la marque lue (et ouvre son lien s'il y en a un) ; [Tout marquer comme lu] ;
// supprimer une notification ou [Tout supprimer] (avec confirmation). On ne peut pas répondre.
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { appelerServeur, messageErreur } from '../../api'
import AppAlerte from '../ui/AppAlerte.vue'
import AppBouton from '../ui/AppBouton.vue'
import AppFenetre from '../ui/AppFenetre.vue'
import { useMessage } from '../../composables/useMessage'
import { useCloche } from '../../composables/useCloche'
import { formaterDateHeure } from '../../outils/dates'

interface NotificationVisible {
  id: number
  titre: string
  texte: string
  lien: string | null
  cree_le: string
  lue: boolean
}
interface MesNotifications {
  notifications: NotificationVisible[]
  non_lues: number
}

const routeur = useRouter()
const { afficherMessage } = useMessage()
const { actualiserNotifications } = useCloche()
const donnees = ref<MesNotifications | null>(null)
const erreur = ref('')
const confirmerTout = ref(false)

async function appeler(chemin: string, envoi?: object) {
  try {
    donnees.value = await appelerServeur<MesNotifications>(chemin, envoi)
    await actualiserNotifications()
  } catch (e) {
    erreur.value = messageErreur(e)
  }
}
onMounted(() => appeler('/api/moi/notifications'))

async function ouvrir(n: NotificationVisible) {
  if (!n.lue) await appeler(`/api/moi/notifications/${n.id}/lue`, {})
  if (n.lien) routeur.push(n.lien)
}

async function toutSupprimer() {
  const nombre = donnees.value?.notifications.length ?? 0
  confirmerTout.value = false
  await appeler('/api/moi/notifications/tout-supprimer', {})
  afficherMessage(`${nombre} notification${nombre > 1 ? 's' : ''} supprimée${nombre > 1 ? 's' : ''}.`)
}
</script>

<template>
  <div class="flex flex-col gap-3">
    <div v-if="donnees?.notifications.length" class="flex flex-wrap items-center justify-between gap-3">
      <p>{{ donnees.non_lues ? `${donnees.non_lues} notification${donnees.non_lues > 1 ? 's' : ''} non lue${donnees.non_lues > 1 ? 's' : ''}.` : 'Tout est lu.' }}</p>
      <div class="flex flex-wrap gap-2">
        <AppBouton v-if="donnees.non_lues" variante="secondaire" petit @click="appeler('/api/moi/notifications/tout-lire', {})">Tout marquer comme lu</AppBouton>
        <AppBouton variante="secondaire" petit @click="confirmerTout = true">Tout supprimer</AppBouton>
      </div>
    </div>
    <AppAlerte v-if="erreur">{{ erreur }}</AppAlerte>
    <div v-if="donnees && !donnees.notifications.length" class="carte p-[18px] text-center">
      <p class="doux">Aucune notification. rafals vous préviendra ici d'un changement sur votre compte ou vos rendez-vous.</p>
    </div>
    <ul v-else-if="donnees" class="carte flex flex-col p-1.5">
      <li v-for="n in donnees.notifications" :key="n.id" class="flex items-start gap-3 rounded-[12px] px-3 py-3 hover:bg-surface2">
        <span class="mt-2 size-2.5 flex-none rounded-full" :class="n.lue ? 'bg-transparent' : 'bg-accent'" aria-hidden="true" />
        <button type="button" class="min-w-0 flex-1 text-left" @click="ouvrir(n)">
          <span :class="n.lue ? 'font-semibold' : 'font-extrabold'">{{ n.titre }}</span>
          <span v-if="!n.lue" class="sr-only"> (non lue)</span>
          <p class="text-[14.5px]" :class="n.lue ? 'text-texte-doux' : 'font-semibold'">{{ n.texte }}</p>
          <span class="doux petit">{{ formaterDateHeure(n.cree_le) }}</span>
        </button>
        <button type="button" class="flex-none rounded-full p-1.5 text-texte-doux hover:text-erreur" :aria-label="`Supprimer « ${n.titre} »`"
          @click="appeler(`/api/moi/notifications/${n.id}/supprimer`, {})">
          <span aria-hidden="true" class="text-[18px] leading-none">×</span>
        </button>
      </li>
    </ul>

    <AppFenetre :ouverte="confirmerTout" titre="Tout supprimer ?" @fermer="confirmerTout = false">
      <p>Supprimer vos {{ donnees?.notifications.length }} notifications ? Elles ne reviendront pas.</p>
      <template #pied>
        <AppBouton variante="danger" @click="toutSupprimer">Oui, tout supprimer</AppBouton>
        <AppBouton variante="secondaire" @click="confirmerTout = false">Annuler</AppBouton>
      </template>
    </AppFenetre>
  </div>
</template>
