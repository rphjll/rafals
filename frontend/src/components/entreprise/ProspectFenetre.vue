<script setup lang="ts">
// Fenêtre « Ajouter un prospect » / « Modifier » (Mon entreprise › Clients, lot 20.2). Le nom seul est obligatoire.
// Les erreurs du serveur (doublon, téléphone trop court…) s'affichent dans la fenêtre, là où l'on regarde.
import { ref, watch } from 'vue'
import { appelerServeur, messageErreur } from '../../api'
import { useMessage } from '../../composables/useMessage'
import { ADRESSE_PROSPECTS, type EtatProspect, OPTIONS_ETAT, type Personne, type ProspectSaisi } from '../../outils/entreprise_prospects'
import AppAlerte from '../ui/AppAlerte.vue'
import AppBouton from '../ui/AppBouton.vue'
import AppChamp from '../ui/AppChamp.vue'
import AppChoix from '../ui/AppChoix.vue'
import AppFenetre from '../ui/AppFenetre.vue'

// « personne » : la ligne à modifier ; absente → ajout d'un nouveau prospect
const props = defineProps<{ ouverte: boolean; personne?: Personne | null }>()
const emit = defineEmits<{ fermer: []; enregistre: [] }>()
const { afficherMessage } = useMessage()

const nom = ref('')
const telephone = ref('')
const email = ref('')
const ville = ref('')
const source = ref('')
const etat = ref<EtatProspect>('a_contacter')
const erreur = ref('')
const envoi = ref(false)

watch(
  () => props.ouverte,
  (ouverte) => {
    if (!ouverte) return
    const p = props.personne
    nom.value = p?.nom ?? ''
    telephone.value = p?.telephone ?? ''
    email.value = p?.email ?? ''
    ville.value = p?.ville ?? ''
    source.value = p?.source ?? ''
    etat.value = p?.etat ?? 'a_contacter'
    erreur.value = ''
  },
)

const vide = (texte: string) => texte.trim() || null

async function enregistrer() {
  erreur.value = ''
  envoi.value = true
  const donnees: ProspectSaisi = {
    nom: nom.value, telephone: vide(telephone.value), email: vide(email.value), ville: vide(ville.value),
    etat: etat.value, source: vide(source.value),
  }
  try {
    const id = props.personne?.prospect_id
    await appelerServeur(id ? `${ADRESSE_PROSPECTS}/${id}` : ADRESSE_PROSPECTS, donnees)
    afficherMessage(id ? `${donnees.nom.trim()} : modifié` : `${donnees.nom.trim()} ajouté à vos clients`)
    emit('enregistre')
  } catch (e) {
    erreur.value = messageErreur(e)
  } finally {
    envoi.value = false
  }
}
</script>

<template>
  <AppFenetre :ouverte="ouverte" :titre="personne?.prospect_id ? `Modifier ${personne.nom}` : 'Ajouter un prospect'" large @fermer="emit('fermer')">
    <p class="doux petit">Une personne qui pourrait devenir votre client : rencontrée sur un chantier, recommandée par un voisin… Elle ne reçoit rien de rafals.</p>
    <form class="grille-prospect" @submit.prevent="enregistrer">
      <div class="large"><AppChamp v-model="nom" etiquette="Nom" obligatoire placeholder="ex. Marc Durand" autocomplete="off" /></div>
      <AppChamp v-model="telephone" etiquette="Téléphone" type="tel" inputmode="tel" placeholder="ex. 06 12 34 56 78" autocomplete="off" />
      <AppChamp v-model="email" etiquette="E-mail" type="email" placeholder="ex. marc.durand@orange.fr" autocomplete="off" />
      <AppChamp v-model="ville" etiquette="Ville" placeholder="ex. Pessac" autocomplete="off" />
      <AppChamp v-model="source" etiquette="D'où vient-il ?" placeholder="ex. voisin de Mme Petit" maxlength="40" autocomplete="off" />
      <AppChoix v-model="etat" class="large" etiquette="Où en êtes-vous ?" :options="OPTIONS_ETAT" />
      <button type="submit" hidden />
    </form>
    <AppAlerte v-if="erreur">{{ erreur }}</AppAlerte>
    <template #pied>
      <AppBouton :occupe="envoi" @click="enregistrer">{{ personne?.prospect_id ? 'Enregistrer les changements' : 'Ajouter ce prospect' }}</AppBouton>
      <AppBouton variante="secondaire" @click="emit('fermer')">Annuler</AppBouton>
    </template>
  </AppFenetre>
</template>

<style scoped>
.grille-prospect {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px 14px;
}
.grille-prospect .large {
  grid-column: 1 / -1;
}
@media (max-width: 560px) {
  .grille-prospect {
    grid-template-columns: 1fr;
  }
}
</style>
