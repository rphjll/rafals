<script setup lang="ts">
// Accord de tes parents, pour les moins de 18 ans (.doc/ihm/RM-COMPTE-IHM.md ; RM-COMPTES.md « Accord des parents en
// ligne »). Depuis le 11/12/2026 : le mineur écrit l'adresse mail d'un parent, le parent reçoit un lien et signe en
// ligne (page « Autorisation parentale »), sans fichier ni administrateur. Ex. Noé, 14 ans → sophie.martin@gmail.com.
import { onMounted, ref } from 'vue'
import { appelerServeur, messageErreur } from '../../api'
import { useCompte, type CompteVisible } from '../../composables/useCompte'
import { useMessage } from '../../composables/useMessage'
import { formaterDate, formaterDateHeure } from '../../outils/dates'
import AppAlerte from '../ui/AppAlerte.vue'
import AppBadge from '../ui/AppBadge.vue'
import AppBouton from '../ui/AppBouton.vue'
import AppChamp from '../ui/AppChamp.vue'
import AppSection from '../ui/AppSection.vue'

interface EtatAccord {
  necessaire: boolean
  statut: 'en_attente' | 'accepte' | 'refuse' | null
  motif_refus: string | null
  depose_le: string | null
  email_parent: string | null
  nom_parent: string | null
  /** « Père », « Mère » ou « Tuteur légal » */
  lien_parent: string | null
  moins_de_15_ans: boolean
}

defineProps<{ compte: CompteVisible }>()
const { chargerCompte } = useCompte()
const { afficherMessage } = useMessage()
const accord = ref<EtatAccord | null>(null)
const emailParent = ref('')
const changerAdresse = ref(false)
const erreur = ref('')
const envoi = ref(false)

async function chargerAccord() {
  accord.value = await appelerServeur<EtatAccord>('/api/moi/accord-parental')
}
onMounted(chargerAccord)

async function envoyer(adresse: string) {
  erreur.value = ''
  envoi.value = true
  try {
    accord.value = await appelerServeur<EtatAccord>('/api/moi/accord-parental/parent', { email_parent: adresse })
    changerAdresse.value = false
    emailParent.value = ''
    afficherMessage(`Demande envoyée à ${accord.value.email_parent}.`)
  } catch (e) {
    erreur.value = messageErreur(e)
  } finally {
    envoi.value = false
  }
}

async function actualiser() {
  await chargerCompte()
  await chargerAccord()
}
</script>

<template>
  <AppSection v-if="accord" titre="Accord de tes parents">
    <!-- Donné -->
    <template v-if="accord.statut === 'accepte'">
      <div><AppBadge etat="ok">Accord donné</AppBadge></div>
      <p v-if="accord.nom_parent" class="text-texte-doux">
        Signé par {{ accord.nom_parent }} ({{ accord.lien_parent?.toLowerCase() }}) le {{ formaterDate(accord.depose_le ?? '') }}.
      </p>
      <p class="text-texte-doux">Tu peux utiliser rafals{{ compte.proposer_possible_le ? '' : ' et proposer tes services' }}.</p>
    </template>

    <!-- Ancien accord en fichier, en attente de l'administrateur -->
    <template v-else-if="accord.statut === 'en_attente' && !accord.email_parent">
      <div><AppBadge etat="attente">En attente de vérification</AppBadge></div>
      <p class="text-texte-doux">Envoyé le {{ formaterDateHeure(accord.depose_le ?? '') }}. Tu verras la réponse ici.</p>
      <div><AppBouton variante="secondaire" @click="actualiser">Actualiser</AppBouton></div>
    </template>

    <!-- Demande partie chez le parent -->
    <template v-else-if="accord.statut === 'en_attente' && !changerAdresse">
      <div><AppBadge etat="attente">En attente de ton parent</AppBadge></div>
      <p>
        Un e-mail est parti le {{ formaterDateHeure(accord.depose_le ?? '') }} à <strong>{{ accord.email_parent }}</strong>.
        Ton parent clique sur le lien, lit l'autorisation et signe : c'est fini.
      </p>
      <p class="text-[13px] text-texte-doux">Il ne le trouve pas ? Qu'il regarde dans ses courriers indésirables.</p>
      <AppAlerte v-if="erreur">{{ erreur }}</AppAlerte>
      <div class="flex flex-wrap gap-2">
        <AppBouton variante="secondaire" @click="actualiser">J'ai l'accord : actualiser</AppBouton>
        <AppBouton variante="secondaire" :occupe="envoi" @click="envoyer(accord.email_parent ?? '')">Renvoyer l’e-mail</AppBouton>
        <AppBouton variante="secondaire" @click="changerAdresse = true">Changer d'adresse</AppBouton>
      </div>
    </template>

    <!-- Rien encore, refusé, ou autre adresse -->
    <template v-else>
      <AppAlerte v-if="accord.statut === 'refuse' && !changerAdresse" etat="attente">
        {{ accord.motif_refus }} Tu peux lui en reparler et renvoyer une demande.
      </AppAlerte>
      <p v-if="accord.moins_de_15_ans">
        Tu as moins de 15 ans : pour écrire aux prestataires, t'abonner ou réserver, il faut l'accord d'un de tes parents.
        En attendant, tu peux seulement regarder.
      </p>
      <p v-else>Pour écrire aux prestataires, réserver{{ compte.proposer_possible_le ? '' : ' ou proposer tes services' }}, il faut l'accord d'un de tes parents.</p>
      <form class="flex flex-col gap-3.5" @submit.prevent="envoyer(emailParent)">
        <AppChamp
          v-model="emailParent"
          etiquette="Adresse e-mail de ton père, de ta mère ou de ton tuteur"
          type="email"
          obligatoire
          aide="Il recevra un lien pour lire l'autorisation et la signer en ligne, en 1 minute."
        />
        <AppAlerte v-if="erreur">{{ erreur }}</AppAlerte>
        <div class="flex flex-wrap gap-2">
          <AppBouton type="submit" :occupe="envoi">Envoyer la demande à mon parent</AppBouton>
          <AppBouton v-if="changerAdresse" variante="secondaire" @click="changerAdresse = false">Annuler</AppBouton>
        </div>
      </form>
    </template>
  </AppSection>
</template>
