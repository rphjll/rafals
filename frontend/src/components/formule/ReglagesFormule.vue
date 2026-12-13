<script setup lang="ts">
// « Paramètres › Ma formule » (prestataire seulement ; .doc/ihm/RM-PARAMETRES-IHM.md ; RM-PAIEMENTS.md § N15) :
// - rafals gratuit : le nécessaire pour travailler, aucune commission ;
// - rafals prémium : tout rafals, sans abonnement, avec une commission mensuelle sur ce qui est encaissé.
// Passer en prémium compte tout de suite ; revenir au gratuit compte le 1er du mois suivant.
// Tant que le prémium n'est pas ouvert (PREMIUM_OUVERT=false, lancement) : tout le monde est en gratuit, la colonne prémium
// dit « Bientôt » et les 5 % ne sont écrits nulle part (Raphael, 13/12/2026).
import { computed, ref, watch } from 'vue'
import { messageErreur } from '../../api'
import { useCompte } from '../../composables/useCompte'
import { useFormule } from '../../composables/useFormule'
import { useMessage } from '../../composables/useMessage'
import { formaterDate } from '../../outils/dates'
import { COMPARATIF } from '../../outils/formules'
import CarteCommission from './CarteCommission.vue'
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
const carteCommission = ref<InstanceType<typeof CarteCommission> | null>(null)

watch(() => compte.value?.prestataire_id ?? null, (id) => chargerFormule(id, true), { immediate: true })

const enPremium = computed(() => profil.value?.premium ?? false) // (faux pour tous tant que le prémium est fermé)
const retour = computed(() => (enPremium.value ? (profil.value?.retour_gratuit_le ?? null) : null))

// Le tableau comparatif gratuit / prémium (une ligne par fonction) : outils/formules.ts. Sa partie « Le prix » (0 % / 5 %)
// n'apparaît que si le prémium est ouvert.
const comparatif = computed(() => COMPARATIF.filter((g) => profil.value?.premium_ouvert || g.titre !== 'Le prix'))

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
    if (choix === 'premium' && (await carteCommission.value?.demanderLaCarte())) return // vers la page de Stripe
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

    <CarteCommission ref="carteCommission" :premium="enPremium" />

    <!-- Comparatif (demande de Raphael du 08/12/2026, « plus dans ce style ») : les 2 formules en tête de colonne avec
         leur prix et leur bouton, puis les fonctions par partie, ✓ vert ou ✗ rouge ; la colonne de sa formule est surlignée -->
    <div class="carte comparatif-carte">
      <div class="text-center">
        <h2 class="text-[22px] font-bold">Ma formule</h2>
        <p class="doux mt-1">Comparez les deux formules</p>
      </div>
      <div class="comparatif-cadre">
        <table class="comparatif">
          <thead>
            <tr>
              <th class="vide" />
              <th class="col" :class="{ actuelle: !enPremium }">
                <span class="nom">Gratuit</span>
                <span class="prix">0 € · sans commission</span>
                <span class="sous">Pour toujours</span>
                <span class="action">
                  <span v-if="!enPremium" class="puce p-ok">Votre formule</span>
                  <span v-else-if="retour" class="sous">À partir du {{ formaterDate(retour) }}</span>
                  <AppBouton v-else variante="secondaire" petit @click="ouvrir('gratuit')">Revenir au gratuit</AppBouton>
                </span>
              </th>
              <th class="col premium" :class="{ actuelle: enPremium }">
                <span class="nom">Prémium</span>
                <template v-if="profil.premium_ouvert">
                  <span class="prix">0 € / mois · 5 % de commission</span>
                  <span class="sous">Sans engagement</span>
                </template>
                <span class="action">
                  <span v-if="enPremium" class="puce p-ok">Votre formule</span>
                  <span v-else-if="!profil.premium_ouvert" class="puce p-neutre">Bientôt</span>
                  <AppBouton v-else petit @click="ouvrir('premium')">Passer en prémium</AppBouton>
                </span>
              </th>
            </tr>
          </thead>
          <tbody v-for="groupe in comparatif" :key="groupe.titre">
            <tr>
              <td class="groupe">{{ groupe.titre }}</td>
              <td class="col" :class="{ actuelle: !enPremium }" />
              <td class="col" :class="{ actuelle: enPremium }" />
            </tr>
            <tr v-for="ligne in groupe.lignes" :key="ligne.texte">
              <td class="fonction">{{ ligne.texte }}</td>
              <td v-for="(valeur, i) in [ligne.gratuit, ligne.premium]" :key="i" class="col valeur" :class="{ actuelle: i === 1 ? enPremium : !enPremium }">
                <span v-if="valeur === true" class="oui" role="img" aria-label="Oui"><AppIcone nom="ok" /></span>
                <span v-else-if="valeur === false" class="non" role="img" aria-label="Non"><AppIcone nom="croix" /></span>
                <b v-else>{{ valeur }}</b>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <AppFenetre
      :ouverte="fenetre !== null"
      :titre="fenetre === 'premium' ? 'Passer en rafals prémium ?' : 'Revenir à rafals gratuit ?'"
      @fermer="fenetre = null"
    >
      <form class="flex flex-col gap-4" @submit.prevent="valider">
        <p v-if="fenetre === 'premium'" class="doux">
          Tout s'ouvre tout de suite, sans abonnement. rafals prend 5 % sur chaque paiement, automatiquement : pour 50 €, c'est 2,50 €.
          Si un client vous paye en espèces, par chèque ou par virement, ces 5 % sont pris sur votre carte bancaire, que vous enregistrez une seule fois sur la page sécurisée de Stripe.
          Chaque mois, une facture vous en donne la liste. Vous pourrez revenir au gratuit quand vous voulez.
        </p>
        <p v-else class="doux">
          Vous gardez le prémium jusqu'au {{ finDuMois }}. Ensuite, plus de commission, et les fonctions prémium
          (Mes clients, carte de visite…) se ferment ; ce que vous y avez déjà fait est gardé.
        </p>
        <AppAlerte v-if="erreur">{{ erreur }}</AppAlerte>
        <div class="f-btns">
          <AppBouton variante="secondaire" @click="fenetre = null">Annuler</AppBouton>
          <AppBouton type="submit" :occupe="enCours">{{ fenetre === 'premium' ? 'Passer en prémium' : 'Revenir au gratuit' }}</AppBouton>
        </div>
      </form>
    </AppFenetre>
  </section>
</template>

<style scoped>
.comparatif-carte {
  padding: 22px 18px;
  display: flex;
  flex-direction: column;
  gap: 18px;
}
.comparatif-cadre {
  overflow-x: auto;
}
.comparatif {
  width: 100%;
  border-collapse: separate;
  border-spacing: 0;
  font-size: 14px;
}
.comparatif .col {
  width: 30%;
  text-align: center;
  border-left: 1px solid var(--bord);
}
.comparatif thead .col {
  padding: 18px 10px;
  vertical-align: top;
  border-top: 1px solid var(--bord);
  border-bottom: 1px solid var(--bord);
}
.comparatif thead .col:last-child {
  border-right: 1px solid var(--bord);
  border-top-right-radius: 12px;
}
.comparatif thead .col:nth-child(2) {
  border-top-left-radius: 12px;
}
.comparatif tbody .col:last-child {
  border-right: 1px solid var(--bord);
}
.comparatif tbody:last-child tr:last-child td {
  padding-bottom: 16px;
  border-bottom: 1px solid var(--bord);
}
.comparatif .nom {
  display: block;
  font-size: 20px;
  font-weight: 800;
}
.comparatif .premium .nom,
.comparatif .premium .prix {
  color: var(--primaire);
}
.comparatif .prix {
  display: block;
  margin-top: 8px;
  font-weight: 700;
}
.comparatif .sous {
  display: block;
  margin-top: 2px;
  font-size: 12.5px;
  color: var(--texte-doux);
}
.comparatif .action {
  display: flex;
  justify-content: center;
  margin-top: 14px;
}
.comparatif .groupe {
  padding: 18px 14px 6px;
  font-size: 16px;
  font-weight: 800;
}
.comparatif .fonction {
  padding: 6px 14px 6px 24px;
}
.comparatif .valeur {
  padding: 5px 8px;
}
.comparatif .oui {
  color: var(--ok);
  font-size: 18px;
  font-weight: 800;
}
.comparatif .non {
  color: var(--erreur);
  font-size: 16px;
  font-weight: 800;
}
.comparatif .actuelle {
  background: var(--primaire-doux);
}
.comparatif tbody tr:first-child td:first-child,
.comparatif .fonction {
  border-left: 1px solid var(--bord);
}
.comparatif tbody:first-of-type tr:first-child td:first-child {
  border-top: 1px solid var(--bord);
  border-top-left-radius: 12px;
}
.comparatif tbody:last-child tr:last-child td:first-child {
  border-bottom-left-radius: 12px;
}
.comparatif tbody:last-child tr:last-child td:last-child {
  border-bottom-right-radius: 12px;
}
@media (max-width: 700px) {
  /* Téléphone (12/12/2026) : les 3 colonnes tiennent dans l'écran, la colonne Prémium se voit en entier sans glisser */
  .comparatif-carte {
    padding: 18px 10px;
  }
  .comparatif {
    table-layout: fixed;
    font-size: 13px;
  }
  .comparatif .nom {
    font-size: 16px;
  }
  .comparatif .col {
    width: 32%;
  }
  .comparatif thead .col {
    padding: 14px 5px;
  }
  .comparatif .action :deep(.btn) {
    width: 100%;
    padding: 8px 4px;
    font-size: 13px;
    line-height: 1.2;
    white-space: normal;
  }
  .comparatif .action :deep(.puce) {
    white-space: normal;
    text-align: center;
  }
  .comparatif .groupe {
    padding: 16px 8px 4px;
    font-size: 14.5px;
  }
  .comparatif .fonction {
    padding: 7px 6px 7px 8px;
    overflow-wrap: break-word;
    hyphens: auto;
  }
}
</style>
