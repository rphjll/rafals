<script setup lang="ts">
// « Paramètres › Ma formule » (prestataire seulement ; .doc/ihm/RM-PARAMETRES-IHM.md ; RM-PAIEMENTS.md § N15) :
// - rafals gratuit : le nécessaire pour travailler, aucune commission ;
// - rafals prémium : tout rafals, sans abonnement, avec une commission mensuelle sur ce qui est encaissé.
// Passer en prémium compte tout de suite ; revenir au gratuit compte le 1er du mois suivant.
// Tant que le prémium n'est pas ouvert (lancement), la ligne prémium dit « Bientôt ».
import { computed, ref, watch } from 'vue'
import { messageErreur } from '../../api'
import { useCompte } from '../../composables/useCompte'
import { useFormule } from '../../composables/useFormule'
import { useMessage } from '../../composables/useMessage'
import { formaterDate } from '../../outils/dates'
import AppAlerte from '../ui/AppAlerte.vue'
import AppBouton from '../ui/AppBouton.vue'
import AppFenetre from '../ui/AppFenetre.vue'
import AppIcone from '../ui/AppIcone.vue'

const { compte } = useCompte()
const { profilFormule: profil, chargerFormule, choisirFormule } = useFormule()
const { afficherMessage } = useMessage()
const fenetre = ref<'premium' | 'gratuit' | null>(null)
const erreur = ref('')
const enCours = ref(false)

watch(() => compte.value?.prestataire_id ?? null, (id) => chargerFormule(id, true), { immediate: true })

const enPremium = computed(() => profil.value?.formule === 'premium')
const retour = computed(() => profil.value?.retour_gratuit_le ?? null)

// Ce que le prémium ajoute (RM-PAIEMENTS N15.3), en mots courts
const AJOUTS = ['Mes clients', 'Encaissé et TVA', 'Carte de visite', 'Déclarer à l’URSSAF', '⚡ Réservation immédiate']

// Le dernier jour du mois en cours, pour « Vous gardez le prémium jusqu'au 31/05 »
const finDuMois = computed(() => {
  const maintenant = new Date()
  const dernier = new Date(maintenant.getFullYear(), maintenant.getMonth() + 1, 0)
  return dernier.toLocaleDateString('fr-FR', { day: '2-digit', month: '2-digit', year: 'numeric' })
})

function ouvrir(quoi: 'premium' | 'gratuit') {
  erreur.value = ''
  fenetre.value = quoi
}

async function valider() {
  if (!fenetre.value) return
  enCours.value = true
  erreur.value = ''
  try {
    const choix = fenetre.value
    await choisirFormule(choix)
    fenetre.value = null
    afficherMessage(
      choix === 'premium'
        ? 'Vous êtes en rafals prémium.'
        : `Vous repasserez en rafals gratuit le ${formaterDate(profil.value?.retour_gratuit_le ?? '')}.`,
    )
  } catch (e) {
    erreur.value = messageErreur(e)
  } finally {
    enCours.value = false
  }
}

async function resterEnPremium() {
  try {
    await choisirFormule('premium')
    afficherMessage('Vous restez en rafals prémium.')
  } catch (e) {
    afficherMessage(messageErreur(e))
  }
}
</script>

<template>
  <section v-if="profil" class="section flex flex-col gap-4">
    <AppAlerte v-if="retour" etat="attente">
      <span class="flex-1">Vous repassez en rafals gratuit le {{ formaterDate(retour) }}.</span>
      <AppBouton variante="secondaire" petit @click="resterEnPremium">Rester en prémium</AppBouton>
    </AppAlerte>

    <div class="carte py-1 px-[18px]">
      <div class="ligne-reglage">
        <span class="ico-rond"><AppIcone nom="coeur" /></span>
        <div class="txt"><b>rafals gratuit</b><span>Le nécessaire pour travailler, carte et factures comprises, sans commission</span></div>
        <span v-if="!enPremium" class="puce p-ok">Votre formule</span>
        <AppBouton v-else-if="!retour" variante="secondaire" petit @click="ouvrir('gratuit')">Revenir au gratuit</AppBouton>
      </div>
      <div class="ligne-reglage">
        <span class="ico-rond"><AppIcone nom="fusee" /></span>
        <div class="txt"><b>rafals prémium</b><span>Tout rafals, sans abonnement : une commission sur ce que vous encaissez</span></div>
        <span v-if="enPremium" class="puce p-ok">Votre formule</span>
        <span v-else-if="!profil.premium_ouvert" class="puce p-neutre">Bientôt</span>
        <AppBouton v-else petit @click="ouvrir('premium')">Passer en prémium</AppBouton>
      </div>
    </div>

    <div class="carte p-[18px]">
      <b>Le prémium ajoute</b>
      <div class="mt-3 flex flex-wrap gap-2">
        <span v-for="ajout in AJOUTS" :key="ajout" class="puce p-neutre">{{ ajout }}</span>
      </div>
    </div>

    <AppFenetre
      :ouverte="fenetre !== null"
      :titre="fenetre === 'premium' ? 'Passer en rafals prémium ?' : 'Revenir à rafals gratuit ?'"
      @fermer="fenetre = null"
    >
      <form class="flex flex-col gap-4" @submit.prevent="valider">
        <p v-if="fenetre === 'premium'" class="doux">
          Tout s'ouvre tout de suite. Chaque mois, rafals vous envoie une facture de commission sur ce que vous avez encaissé.
          Vous pourrez revenir au gratuit quand vous voulez.
        </p>
        <p v-else class="doux">
          Vous gardez le prémium jusqu'au {{ finDuMois }}. Ensuite, plus de commission, et les fonctions prémium
          (Mes clients, carte de visite…) se ferment ; ce que vous y avez déjà fait est gardé.
        </p>
        <AppAlerte v-if="erreur">{{ erreur }}</AppAlerte>
        <AppBouton type="submit" pleine-largeur :occupe="enCours">
          {{ fenetre === 'premium' ? 'Passer en prémium' : 'Revenir au gratuit' }}
        </AppBouton>
      </form>
    </AppFenetre>
  </section>
</template>
