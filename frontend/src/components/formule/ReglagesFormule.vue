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
import { COMPARATIF } from '../../outils/formules'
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

// Le tableau comparatif gratuit / prémium (une ligne par fonction) : outils/formules.ts
const marque = (valeur: boolean | string) => (valeur === true ? '✓' : valeur === false ? '—' : valeur)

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

    <!-- Comparatif ligne par ligne ; la colonne de sa formule est surlignée -->
    <div class="carte overflow-x-auto p-[18px]">
      <table class="comparatif w-full text-[14px]">
        <thead>
          <tr>
            <th class="text-left font-semibold">Comparer</th>
            <th :class="{ actuelle: !enPremium }">Gratuit</th>
            <th :class="{ actuelle: enPremium }">Prémium</th>
          </tr>
        </thead>
        <tbody v-for="groupe in COMPARATIF" :key="groupe.titre">
          <tr><td colspan="3" class="groupe">{{ groupe.titre }}</td></tr>
          <tr v-for="ligne in groupe.lignes" :key="ligne.texte">
            <td>{{ ligne.texte }}</td>
            <td :class="['valeur', { actuelle: !enPremium, oui: ligne.gratuit === true }]">{{ marque(ligne.gratuit) }}</td>
            <td :class="['valeur', { actuelle: enPremium, oui: ligne.premium === true }]">{{ marque(ligne.premium) }}</td>
          </tr>
        </tbody>
      </table>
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

<style scoped>
.comparatif th,
.comparatif td {
  padding: 9px 8px;
  border-bottom: 1px solid var(--bord);
}
.comparatif th:not(:first-child),
.comparatif .valeur {
  width: 92px;
  text-align: center;
  font-weight: 700;
  color: var(--texte-doux);
}
.comparatif .oui {
  color: var(--ok);
}
.comparatif .actuelle {
  background: var(--primaire-doux);
}
.comparatif .groupe {
  padding-top: 16px;
  font-size: 12.5px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: var(--texte-doux);
}
</style>
