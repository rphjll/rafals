<script setup lang="ts">
// Administration › Communications (lot 19.4, .doc/ihm/RM-ADMINISTRATION-IHM.md ; RM-NOTIFICATIONS.md § 4) :
// écrire à un compte, à plusieurs, à tous les clients ou à tous les prestataires ; par notification, e-mail ou les
// deux ; puis l'historique (envoyés, échecs), qu'on peut vider. Les gens ne peuvent pas répondre.
// Ex. « Tous les prestataires » · « Les deux » · « Nouvelle fonction : les réductions » → « Envoyé : 412 · Échec : 3 ».
import { computed, onMounted, ref } from 'vue'
import { appelerServeur, messageErreur } from '../../api'
import { useMessage } from '../../composables/useMessage'
import { formaterDateHeure } from '../../outils/dates'
import AppAlerte from '../ui/AppAlerte.vue'
import AppBadge from '../ui/AppBadge.vue'
import AppBouton from '../ui/AppBouton.vue'
import AppChamp from '../ui/AppChamp.vue'
import AppChoix from '../ui/AppChoix.vue'
import AppFenetre from '../ui/AppFenetre.vue'
import AppSection from '../ui/AppSection.vue'
import AppZoneTexte from '../ui/AppZoneTexte.vue'

type Destinataires = 'un' | 'plusieurs' | 'clients' | 'prestataires'
type Canal = 'notification' | 'email' | 'les_deux'
interface CommunicationVisible {
  id: number
  cree_le: string
  auteur: string
  destinataires: Destinataires
  nombre_choisis: number | null
  canal: Canal
  titre: string
  texte: string
  envoyes: number
  echecs: number
}

const POUR: { valeur: Destinataires; texte: string }[] = [
  { valeur: 'un', texte: 'Un compte' },
  { valeur: 'plusieurs', texte: 'Plusieurs comptes' },
  { valeur: 'clients', texte: 'Tous les clients' },
  { valeur: 'prestataires', texte: 'Tous les prestataires' },
]
const PAR: { valeur: Canal; texte: string; detail: string }[] = [
  { valeur: 'notification', texte: 'Notification', detail: 'Onglet « Notifications » et téléphone si activé' },
  { valeur: 'email', texte: 'E-mail', detail: 'Information de service' },
  { valeur: 'les_deux', texte: 'Les deux', detail: 'Notification et e-mail' },
]
const nomPour = (c: CommunicationVisible) =>
  c.nombre_choisis !== null ? `${c.nombre_choisis} compte${c.nombre_choisis > 1 ? 's' : ''}` : POUR.find((p) => p.valeur === c.destinataires)?.texte
const nomPar = (canal: Canal) => PAR.find((p) => p.valeur === canal)?.texte

const { afficherMessage } = useMessage()
const historique = ref<CommunicationVisible[]>([])
const destinataires = ref<Destinataires>('prestataires')
const canal = ref<Canal>('notification')
const adresses = ref('')
const titre = ref('')
const texte = ref('')
const erreur = ref('')
const enCours = ref(false)
const confirmerEnvoi = ref(false)
const confirmerVider = ref(false)
const choisis = computed(() => destinataires.value === 'un' || destinataires.value === 'plusieurs')

async function appeler(chemin: string, envoi?: object) {
  historique.value = await appelerServeur<CommunicationVisible[]>(chemin, envoi)
}
onMounted(() => appeler('/api/admin/communications').catch((e) => (erreur.value = messageErreur(e))))

async function envoyer() {
  confirmerEnvoi.value = false
  erreur.value = ''
  enCours.value = true
  try {
    await appeler('/api/admin/communications', {
      destinataires: destinataires.value, canal: canal.value, titre: titre.value, texte: texte.value,
      emails: choisis.value ? adresses.value.split(/[\s,;]+/).filter(Boolean) : [],
    })
    const dernier = historique.value[0]
    afficherMessage(`Message envoyé : ${dernier?.envoyes ?? 0} envoyé${(dernier?.envoyes ?? 0) > 1 ? 's' : ''}${dernier?.echecs ? `, ${dernier.echecs} échec${dernier.echecs > 1 ? 's' : ''}` : ''}.`)
    titre.value = texte.value = adresses.value = ''
  } catch (e) {
    erreur.value = messageErreur(e)
  } finally {
    enCours.value = false
  }
}

async function supprimer(c: CommunicationVisible) {
  try {
    await appeler(`/api/admin/communications/${c.id}/supprimer`, {})
    afficherMessage('Message retiré de l’historique.')
  } catch (e) {
    afficherMessage(messageErreur(e), 'erreur')
  }
}

async function vider() {
  confirmerVider.value = false
  try {
    await appeler('/api/admin/communications/tout-supprimer', {})
    afficherMessage('Historique vidé.')
  } catch (e) {
    afficherMessage(messageErreur(e), 'erreur')
  }
}
</script>

<template>
  <div class="flex flex-col gap-4">
    <AppSection titre="Écrire un message">
      <form class="flex flex-col gap-4" @submit.prevent="confirmerEnvoi = true">
        <AppChoix v-model="destinataires" etiquette="À qui ?" :options="POUR" obligatoire />
        <AppZoneTexte v-if="choisis" v-model="adresses" etiquette="Adresses e-mail" :maximum="5000" obligatoire
          :aide="destinataires === 'un' ? 'ex. marie.dupont@gmail.com' : 'Une par ligne, ou séparées par des virgules'" />
        <AppChoix v-model="canal" etiquette="Comment ?" :options="PAR" obligatoire />
        <AppChamp v-model="titre" etiquette="Titre" obligatoire aide="ex. « Nouvelle fonction : les réductions » (3 à 120 caractères)" />
        <AppZoneTexte v-model="texte" etiquette="Message" :maximum="2000" obligatoire aide="Les gens ne pourront pas répondre." />
        <AppAlerte v-if="erreur">{{ erreur }}</AppAlerte>
        <div><AppBouton type="submit" :occupe="enCours">Envoyer…</AppBouton></div>
      </form>
    </AppSection>

    <AppSection titre="Historique">
      <template #action>
        <AppBouton v-if="historique.length" variante="secondaire" petit @click="confirmerVider = true">Tout supprimer</AppBouton>
      </template>
      <p v-if="!historique.length" class="text-texte-doux">Aucun message envoyé.</p>
      <ul v-else class="flex flex-col gap-2">
        <li v-for="c in historique" :key="c.id" class="flex items-start gap-3 rounded-rafals border border-bord p-3 text-[14px]">
          <div class="min-w-0 flex-1">
            <span class="doux petit">{{ formaterDateHeure(c.cree_le) }} · {{ nomPour(c) }} · {{ nomPar(c.canal) }} · {{ c.auteur }}</span>
            <p class="font-bold">{{ c.titre }}</p>
            <p class="whitespace-pre-line text-texte-doux">{{ c.texte }}</p>
            <div class="mt-1 flex flex-wrap gap-1.5">
              <AppBadge etat="ok">Envoyé : {{ c.envoyes }}</AppBadge>
              <AppBadge v-if="c.echecs" etat="erreur">Échec de l'envoi : {{ c.echecs }}</AppBadge>
            </div>
          </div>
          <button type="button" class="flex-none rounded-full p-1.5 text-texte-doux hover:text-erreur" :aria-label="`Retirer « ${c.titre} » de l'historique`" @click="supprimer(c)">
            <span aria-hidden="true" class="text-[18px] leading-none">×</span>
          </button>
        </li>
      </ul>
    </AppSection>

    <AppFenetre :ouverte="confirmerEnvoi" titre="Envoyer ce message ?" @fermer="confirmerEnvoi = false">
      <p>« {{ titre }} » partira tout de suite à : <b>{{ POUR.find((p) => p.valeur === destinataires)?.texte }}</b>, par <b>{{ nomPar(canal) }}</b>. On ne peut pas l'annuler.</p>
      <template #pied>
        <AppBouton @click="envoyer">Envoyer</AppBouton>
        <AppBouton variante="secondaire" @click="confirmerEnvoi = false">Annuler</AppBouton>
      </template>
    </AppFenetre>
    <AppFenetre :ouverte="confirmerVider" titre="Vider l'historique ?" @fermer="confirmerVider = false">
      <p>Supprimer les {{ historique.length }} messages de l'historique ? Les notifications déjà reçues restent chez les gens.</p>
      <template #pied>
        <AppBouton variante="danger" @click="vider">Oui, tout supprimer</AppBouton>
        <AppBouton variante="secondaire" @click="confirmerVider = false">Annuler</AppBouton>
      </template>
    </AppFenetre>
  </div>
</template>
