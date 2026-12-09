<script setup lang="ts">
// « Paramètres › Mes agences » (lot 19.18 ; .doc/ihm/RM-PARAMETRES-IHM.md ; RM-PRESTATAIRES.md « Lot 19.18 »).
// Responsable : ses agences (une fiche chacune, son SIRET), « Je gère : … », [Ajouter une agence], ses employés.
// Tout le monde : les invitations reçues ([Accepter] / [Refuser]) et les agences où il est employé ([Voir l'agenda]).
// Ex. Léa : « Coiffure Léa Pessac » (gérée en ce moment) et « Coiffure Léa Talence » ; Sarah, employée à Talence.
import { onMounted, ref } from 'vue'
import { appelerServeur, messageErreur } from '../../api'
import { useCompte } from '../../composables/useCompte'
import { useMessage } from '../../composables/useMessage'
import { formaterDate } from '../../outils/dates'
import type { CommuneVisible } from '../../outils/prestataires'
import AppChoixCommune from '../AppChoixCommune.vue'
import AppAlerte from '../ui/AppAlerte.vue'
import AppBadge from '../ui/AppBadge.vue'
import AppBouton from '../ui/AppBouton.vue'
import AppCase from '../ui/AppCase.vue'
import AppChamp from '../ui/AppChamp.vue'
import AppFenetre from '../ui/AppFenetre.vue'

interface Employe { id: number; nom: string; email: string; statut: 'invite' | 'actif'; invite_le: string }
interface Agence {
  id: number; nom_affiche: string; ville: string; siret: string | null; siret_statut: string; statut: string
  active: boolean; stripe_commun: boolean; employes: Employe[]
}
interface Invitation { id: number; agence_id: number; agence: string; statut: 'invite' | 'actif'; invite_le: string }
interface MesAgences { agences: Agence[]; invitations: Invitation[] }

const { compte, chargerCompte } = useCompte()
const { afficherMessage } = useMessage()
const donnees = ref<MesAgences | null>(null)
const erreur = ref('')

// Fenêtre « Ajouter une agence »
const ajoutOuvert = ref(false)
const nom = ref('')
const ville = ref<CommuneVisible | null>(null)
const siret = ref('')
const stripeCommun = ref(true)
const erreurAjout = ref('')
const enCours = ref(false)
// Invitation d'un employé : l'adresse tapée, par agence
const adresses = ref<Record<number, string>>({})

async function appeler(chemin: string, envoi?: object, reussite?: string) {
  try {
    donnees.value = await appelerServeur<MesAgences>(chemin, envoi)
    if (reussite) afficherMessage(reussite)
    return true
  } catch (e) {
    if (envoi) afficherMessage(messageErreur(e), 'erreur')
    else erreur.value = messageErreur(e)
    return false
  }
}
onMounted(() => appeler('/api/moi/agences'))

async function choisir(a: Agence) {
  if (await appeler(`/api/moi/agences/${a.id}/choisir`, {}, `Vous gérez maintenant « ${a.nom_affiche} ».`)) await chargerCompte()
}

async function ajouter() {
  erreurAjout.value = ''
  enCours.value = true
  try {
    donnees.value = await appelerServeur<MesAgences>('/api/moi/agences', {
      nom_affiche: nom.value, commune_id: ville.value?.id ?? 0, siret: siret.value, stripe_commun: stripeCommun.value,
    })
    ajoutOuvert.value = false
    afficherMessage(`Agence « ${nom.value} » ajoutée : vous la gérez maintenant.`)
    nom.value = siret.value = ''
    ville.value = null
    await chargerCompte()
  } catch (e) {
    erreurAjout.value = messageErreur(e)
  } finally {
    enCours.value = false
  }
}

async function inviter(a: Agence) {
  const email = (adresses.value[a.id] ?? '').trim()
  if (await appeler(`/api/moi/agences/${a.id}/employes`, { email }, `Invitation envoyée à ${email}.`)) adresses.value[a.id] = ''
}

const retirer = (e: Employe) => appeler(`/api/moi/employes/${e.id}/retirer`, {}, e.statut === 'actif' ? `${e.nom} n'est plus employé·e.` : 'Invitation annulée.')
const repondre = (i: Invitation, accepter: boolean) =>
  appeler(`/api/moi/invitations/${i.id}`, { accepter }, accepter ? `Vous gérez maintenant l'agenda de « ${i.agence} ».` : 'Invitation refusée.')
const quitter = (i: Invitation) => appeler(`/api/moi/employes/${i.id}/retirer`, {}, `Vous avez quitté « ${i.agence} ».`)
const etatSiret = (a: Agence) => (a.siret_statut === 'verifie' ? 'vérifié' : a.siret ? 'à vérifier' : 'absent')
</script>

<template>
  <div class="flex flex-col gap-6">
    <AppAlerte v-if="erreur">{{ erreur }}</AppAlerte>

    <!-- Les agences où l'on m'invite ou m'emploie -->
    <section v-if="donnees?.invitations.length" class="section">
      <h2>Agences où je travaille</h2>
      <div class="carte flex flex-col gap-3 p-[18px]">
        <div v-for="i in donnees.invitations" :key="i.id" class="flex flex-wrap items-center gap-3">
          <div class="mr-auto min-w-0">
            <b>{{ i.agence }}</b>
            <p class="doux petit">{{ i.statut === 'invite' ? `Vous invite depuis le ${formaterDate(i.invite_le)} à gérer son agenda.` : 'Vous gérez son agenda.' }}</p>
          </div>
          <template v-if="i.statut === 'invite'">
            <AppBouton petit @click="repondre(i, true)">Accepter</AppBouton>
            <AppBouton petit variante="secondaire" @click="repondre(i, false)">Refuser</AppBouton>
          </template>
          <template v-else>
            <RouterLink class="btn btn-1 btn-petit" :to="`/agences/${i.agence_id}/agenda`">Voir l'agenda</RouterLink>
            <AppBouton petit variante="secondaire" @click="quitter(i)">Quitter</AppBouton>
          </template>
        </div>
      </div>
    </section>

    <!-- Mes agences (responsable) -->
    <section v-if="compte?.prestataire_id && donnees" class="section">
      <div class="flex flex-wrap items-center justify-between gap-3">
        <h2>Mes agences</h2>
        <AppBouton petit variante="secondaire" @click="ajoutOuvert = true">Ajouter une agence…</AppBouton>
      </div>
      <p class="doux petit">Chaque agence a sa page, ses avis, son agenda et son SIRET. « Mon agenda », « Mon activité » et les devis montrent l'agence que vous gérez.</p>
      <div v-for="a in donnees.agences" :key="a.id" class="carte flex flex-col gap-3 p-[18px]">
        <div class="flex flex-wrap items-center gap-3">
          <div class="mr-auto min-w-0">
            <b>{{ a.nom_affiche }}</b>
            <p class="doux petit">{{ a.ville }} · SIRET {{ a.siret ?? '—' }} ({{ etatSiret(a) }})<template v-if="a.stripe_commun"> · Stripe commun</template></p>
          </div>
          <AppBadge v-if="a.active" etat="ok">Gérée en ce moment</AppBadge>
          <AppBouton v-else-if="donnees.agences.length > 1" petit variante="secondaire" @click="choisir(a)">Gérer cette agence</AppBouton>
        </div>
        <div class="flex flex-col gap-2">
          <b class="petit">Employés</b>
          <p v-if="!a.employes.length" class="doux petit">Aucun employé. Un employé voit les rendez-vous de l'agence et ferme des créneaux de son agenda ; il ne touche ni à l'argent, ni à la page, ni aux réglages.</p>
          <div v-for="e in a.employes" :key="e.id" class="flex flex-wrap items-center gap-2">
            <span class="mr-auto">{{ e.nom }} <span class="doux petit">{{ e.email }}</span></span>
            <AppBadge :etat="e.statut === 'actif' ? 'ok' : 'neutre'">{{ e.statut === 'actif' ? 'employé·e' : 'invité·e' }}</AppBadge>
            <AppBouton petit variante="secondaire" @click="retirer(e)">{{ e.statut === 'actif' ? 'Retirer' : 'Annuler' }}</AppBouton>
          </div>
          <form class="flex flex-wrap items-end gap-2" @submit.prevent="inviter(a)">
            <div class="min-w-[220px] flex-1">
              <AppChamp v-model="adresses[a.id]" etiquette="Inviter un employé" type="email" aide="L'adresse de son compte rafals, ex. sarah.martin@gmail.com" />
            </div>
            <AppBouton type="submit" petit>Inviter</AppBouton>
          </form>
        </div>
      </div>
    </section>

    <p v-if="donnees && !compte?.prestataire_id && !donnees.invitations.length" class="doux">
      Aucune agence. Quand un prestataire vous invite à gérer l'agenda de son agence, l'invitation arrive ici.
    </p>

    <AppFenetre :ouverte="ajoutOuvert" titre="Ajouter une agence" @fermer="ajoutOuvert = false">
      <form id="ajout-agence" class="flex flex-col gap-4" @submit.prevent="ajouter">
        <p class="doux petit">La nouvelle agence reprend les métiers, la présentation, les réglages de l'agenda et la formule de l'agence que vous gérez. Ses horaires sont à remplir dans « Mon agenda ».</p>
        <AppChamp v-model="nom" etiquette="Nom de l'agence" obligatoire aide="ex. « Coiffure Léa Talence »" />
        <AppChoixCommune v-model="ville" obligatoire />
        <AppChamp v-model="siret" etiquette="SIRET de cette agence" obligatoire aide="14 chiffres : chaque établissement a le sien" />
        <AppCase v-model="stripeCommun" texte="Encaisser sur le même compte Stripe que l'agence que je gère" />
        <AppAlerte v-if="erreurAjout">{{ erreurAjout }}</AppAlerte>
      </form>
      <template #pied>
        <AppBouton type="submit" form="ajout-agence" :occupe="enCours">Ajouter</AppBouton>
        <AppBouton variante="secondaire" @click="ajoutOuvert = false">Annuler</AppBouton>
      </template>
    </AppFenetre>
  </div>
</template>
