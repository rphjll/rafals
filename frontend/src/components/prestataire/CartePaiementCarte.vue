<script setup lang="ts">
// Mon activité › Paiement par carte (.doc/ihm/RM-PROPOSER-IHM.md ; RM-PAIEMENTS.md, lot 5.2) : à activer (case du
// mandat de facturation, puis la page de Stripe), en vérification par Stripe, activé. Ouvert aussi sans SIRET depuis
// le 25/11/2026 (demande de Raphael) : il suffit de relier son compte Stripe.
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { appelerServeur, messageErreur } from '../../api'
import { useCompte } from '../../composables/useCompte'
import { useFormule } from '../../composables/useFormule'
import { useMessage } from '../../composables/useMessage'
import { formaterDate } from '../../outils/dates'
import type { EtatCarte } from '../../outils/paiements'
import AppAlerte from '../ui/AppAlerte.vue'
import AppBadge from '../ui/AppBadge.vue'
import AppBouton from '../ui/AppBouton.vue'
import AppCase from '../ui/AppCase.vue'
import AppSection from '../ui/AppSection.vue'

const route = useRoute()
const routeur = useRouter()
const { afficherMessage } = useMessage()
const { compte } = useCompte()
// 5 % pour rafals seulement en prémium (RM-PAIEMENTS N15) : l'exemple change selon la formule
const { premium, chargerFormule } = useFormule()
const etat = ref<EtatCarte | null>(null)
const mandat = ref(false)
const erreur = ref('')
const envoiEnCours = ref(false)

async function charger(apresStripe = false) {
  try {
    etat.value = await appelerServeur<EtatCarte>('/api/moi/prestataire/paiement-carte')
    if (apresStripe) afficherMessage(etat.value.pret ? 'Paiement par carte activé.' : 'Toujours en cours de vérification par Stripe.')
  } catch (e) {
    erreur.value = messageErreur(e)
  }
}
onMounted(async () => {
  await Promise.all([charger(), chargerFormule(compte.value?.prestataire_id ?? null)])
  // Retour de la page de Stripe (?stripe=retour) : message, puis l'adresse redevient propre
  if (route.query.stripe) {
    if (route.query.stripe === 'retour' && etat.value && !etat.value.pret) afficherMessage('Merci : Stripe vérifie vos informations.')
    routeur.replace({ query: {} })
  }
})

const badge = computed(() => {
  const e = etat.value
  if (!e) return { etat: 'neutre' as const, texte: 'espèces seulement' }
  if (e.pret) return { etat: 'ok' as const, texte: 'activé' }
  if (e.compte_cree) return { etat: 'attente' as const, texte: 'vérification par Stripe' }
  return { etat: 'neutre' as const, texte: 'pas activé' }
})

/** Vers la page de Stripe (identité et RIB) : la première fois avec l'accord du mandat de facturation */
async function allerChezStripe() {
  erreur.value = ''
  envoiEnCours.value = true
  try {
    const { adresse } = await appelerServeur<{ adresse: string }>('/api/moi/prestataire/paiement-carte', { mandat: mandat.value })
    window.location.href = adresse
  } catch (e) {
    erreur.value = messageErreur(e) // ex. « Cochez la case : vous acceptez que rafals fasse vos factures à votre place. »
    envoiEnCours.value = false
  }
}
</script>

<template>
  <AppSection v-if="etat" titre="Paiement par carte">
    <template v-if="etat.ouvert" #action><AppBadge :etat="badge.etat">{{ badge.texte }}</AppBadge></template>

    <p v-if="!etat.ouvert" class="text-[14px] text-texte-doux">Le paiement par carte arrivera bientôt sur rafals.</p>

    <template v-else-if="etat.pret">
      <p>Vous pouvez accepter la carte dans vos propositions.</p>
      <p class="text-[13.5px] text-texte-doux">
        <template v-if="etat.mandat_facturation_le">Mandat de facturation accepté le {{ formaterDate(etat.mandat_facturation_le) }}. </template>
        Vos paiements : « Mon agenda › Paiements ».
      </p>
    </template>

    <template v-else-if="etat.compte_cree">
      <AppAlerte etat="attente">
        Stripe vérifie vos informations : cela prend de quelques minutes à 2 jours. Vos propositions restent en espèces en attendant.
      </AppAlerte>
      <AppAlerte v-if="erreur">{{ erreur }}</AppAlerte>
      <div class="flex flex-wrap gap-2">
        <AppBouton variante="secondaire" :occupe="envoiEnCours" @click="allerChezStripe">Continuer chez Stripe</AppBouton>
        <AppBouton variante="secondaire" @click="charger(true)">Actualiser</AppBouton>
      </div>
    </template>

    <template v-else>
      <p class="text-[14px] text-texte-doux">
        Vos clients paient en réservant, sur la page sécurisée de Stripe. L'argent reste bloqué jusqu'au rendez-vous, puis
        arrive sur votre compte en banque 48 h après.
      </p>
      <p v-if="!etat.siret_verifie" class="text-[14px] text-texte-doux">
        Sans SIRET aussi : Stripe vous demande seulement votre pièce d'identité et votre RIB. Sans SIRET, pas de facture.
      </p>
      <dl class="grid grid-cols-[auto_1fr] gap-x-4 gap-y-1 text-[14px]">
        <dt class="text-texte-doux">Exemple</dt>
        <dd v-if="premium">Coupe à 50 € : Stripe 1,00 € de frais, vous recevez <b>49,00 €</b> ; le 1er du mois, rafals vous facture 2,50 € (5 %).</dd>
        <dd v-else>Coupe à 50 € : rafals ne garde rien (rafals gratuit), Stripe 1,00 € de frais, vous recevez <b>49,00 €</b>.</dd>
        <dt class="text-texte-doux">Remboursements</dt>
        <dd>Si vous refusez, annulez ou êtes absent, le client est remboursé et les frais de Stripe restent à votre charge.</dd>
      </dl>
      <AppCase v-if="!etat.mandat_facturation_le" v-model="mandat" texte="J'accepte que rafals fasse mes factures à ma place, à mon nom (mandat de facturation). *" />
      <AppAlerte v-if="erreur">{{ erreur }}</AppAlerte>
      <div><AppBouton :occupe="envoiEnCours" @click="allerChezStripe">Activer le paiement par carte</AppBouton></div>
      <p class="text-[13.5px] text-texte-doux">Vous allez sur la page de Stripe pour donner votre identité et votre RIB, puis vous revenez ici.</p>
    </template>
  </AppSection>
</template>
