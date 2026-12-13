<script setup lang="ts">
// Mon activité › Paiement par carte (.doc/ihm/RM-PROPOSER-IHM.md ; RM-PAIEMENTS.md, lot 5.2) : à activer (case du
// mandat de facturation, puis la page de Stripe), en vérification par Stripe, activé. Ouvert aussi sans SIRET depuis
// le 25/11/2026 (demande de Raphael) : il suffit de relier son compte Stripe. Le déroulé en 3 étapes (13/12/2026) : le
// compte est relié à rafals dès qu'il est créé, qu'il ait déjà un compte Stripe ou non (RM-PAIEMENTS N17).
import { computed, inject, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { appelerServeur, messageErreur } from '../../api'
import { useCompte } from '../../composables/useCompte'
import { useFormule } from '../../composables/useFormule'
import { useMessage } from '../../composables/useMessage'
import { formaterDate } from '../../outils/dates'
import type { EtatCarte } from '../../outils/paiements'
import { CLE_LISTE_LIGNES, ligneDe } from '../../outils/profil'
import AppAlerte from '../ui/AppAlerte.vue'
import AppBadge from '../ui/AppBadge.vue'
import AppBouton from '../ui/AppBouton.vue'
import AppCase from '../ui/AppCase.vue'
import AppSection from '../ui/AppSection.vue'

const route = useRoute()
const routeur = useRouter()
const { afficherMessage } = useMessage()
const { compte } = useCompte()
const liste = inject(CLE_LISTE_LIGNES, null) // « Mon profil » : la ligne à déplier au retour de Stripe
// 5 % pour rafals seulement en prémium (RM-PAIEMENTS N15) : l'exemple change selon la formule
const { premium, chargerFormule } = useFormule()
const etat = ref<EtatCarte | null>(null)
const mandat = ref(false)
const erreur = ref('')
const envoiEnCours = ref(false)

async function charger(apresStripe = false) {
  try {
    etat.value = await appelerServeur<EtatCarte>('/api/moi/prestataire/paiement-carte')
    if (apresStripe) afficherMessage(etat.value.pret ? 'Paiement par carte activé.' : `Pas encore activé : ${badge.value.texte}.`)
  } catch (e) {
    erreur.value = messageErreur(e)
  }
}
onMounted(async () => {
  await Promise.all([charger(), chargerFormule(compte.value?.prestataire_id ?? null)])
  // Retour de la page de Stripe (?stripe=retour) : la ligne s'ouvre, l'adresse redevient propre. « recommencer » : la page
  // de Stripe avait expiré (elle ne sert qu'une fois) → une nouvelle s'ouvre toute seule.
  const retour = route.query.stripe
  if (!retour) return
  const cle = ligneDe('Paiement par carte').cle
  if (liste && !liste.ouvertes.value.has(cle)) liste.basculer(cle)
  await routeur.replace({ query: { onglet: 'activite' } })
  if (retour === 'recommencer' && etat.value?.ouvert && etat.value.compte_cree && !etat.value.pret) await allerChezStripe()
  else if (etat.value?.pret) afficherMessage('Paiement par carte activé.')
  else if (etat.value?.etape === 'verification') afficherMessage('Merci : Stripe vérifie vos informations.')
})

const badge = computed(() => {
  const e = etat.value
  if (!e) return { etat: 'neutre' as const, texte: 'espèces seulement' }
  if (e.pret) return { etat: 'ok' as const, texte: 'activé' }
  if (!e.ouvert) return { etat: 'neutre' as const, texte: 'bientôt' }
  if (e.etape === 'a_finir') return { etat: 'attente' as const, texte: 'à finir' }
  if (e.etape === 'piece_demandee') return { etat: 'attente' as const, texte: 'document demandé' }
  if (e.etape === 'refuse') return { etat: 'erreur' as const, texte: 'refusé par Stripe' }
  if (e.compte_cree) return { etat: 'attente' as const, texte: 'vérification par Stripe' }
  return { etat: 'neutre' as const, texte: 'pas activé' }
})

/** Compte créé, pas encore prêt : ce qu'il reste à faire */
const SUITE: Partial<Record<EtatCarte['etape'], string>> = {
  a_finir: 'Votre compte est relié à rafals, mais il reste des informations à donner chez Stripe (identité ou RIB).',
  verification: 'Stripe vérifie vos informations : cela prend de quelques minutes à 2 jours. Vous n\'avez rien à faire.',
  piece_demandee: 'Stripe vous demande encore quelque chose, par exemple une photo plus nette de votre pièce d\'identité.',
  refuse: 'Stripe a refusé d\'ouvrir votre compte. Écrivez à Stripe pour savoir pourquoi : rafals ne peut pas changer cette décision.',
}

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
    <template #action><AppBadge :etat="badge.etat">{{ badge.texte }}</AppBadge></template>

    <template v-if="etat.ouvert && etat.pret">
      <p>Vous pouvez accepter la carte dans vos propositions.</p>
      <p class="text-[13.5px] text-texte-doux">
        <template v-if="etat.mandat_facturation_le">Mandat de facturation accepté le {{ formaterDate(etat.mandat_facturation_le) }}. </template>
        Vos paiements : « Mon agenda › Paiements ».
      </p>
    </template>

    <template v-else-if="etat.ouvert && etat.compte_cree">
      <AppAlerte :etat="etat.etape === 'refuse' ? 'erreur' : 'attente'">{{ SUITE[etat.etape] }} En attendant, vos clients vous paient en espèces.</AppAlerte>
      <AppAlerte v-if="erreur">{{ erreur }}</AppAlerte>
      <div class="flex flex-wrap gap-2">
        <AppBouton v-if="etat.etape !== 'refuse'" :variante="etat.etape === 'verification' ? 'secondaire' : 'principal'" :occupe="envoiEnCours" @click="allerChezStripe">
          Continuer chez Stripe
        </AppBouton>
        <AppBouton variante="secondaire" @click="charger(true)">Actualiser</AppBouton>
      </div>
    </template>

    <template v-else>
      <AppAlerte v-if="!etat.ouvert" etat="neutre">Bientôt sur rafals. Vous n'avez rien à faire pour l'instant : voici comment ça se passera.</AppAlerte>
      <p class="text-[14px] text-texte-doux">
        Vos clients paient en réservant, sur la page sécurisée de Stripe. L'argent reste bloqué jusqu'au rendez-vous, puis
        arrive sur votre compte en banque 48 h après.
      </p>
      <p v-if="!etat.siret_verifie" class="text-[14px] text-texte-doux">
        Sans SIRET aussi : Stripe vous demande seulement votre pièce d'identité et votre RIB. Sans SIRET, pas de facture.
      </p>
      <dl class="grid grid-cols-[auto_1fr] gap-x-4 gap-y-1 text-[14px]">
        <dt class="text-texte-doux">Exemple</dt>
        <dd v-if="premium">Coupe à 50 € : rafals garde 2,50 € (5 %), Stripe 1,00 € de frais, vous recevez <b>46,50 €</b>.</dd>
        <dd v-else>Coupe à 50 € : rafals ne garde rien (rafals gratuit), Stripe 1,00 € de frais, vous recevez <b>49,00 €</b>.</dd>
        <dt class="text-texte-doux">Remboursements</dt>
        <dd>Si vous refusez, annulez ou êtes absent, le client est remboursé et les frais de Stripe restent à votre charge.</dd>
      </dl>
      <ol class="etapes">
        <li><b>Vous appuyez sur [Activer le paiement par carte].</b> La page sécurisée de Stripe s'ouvre.</li>
        <li>
          <b>Pas de compte Stripe ?</b> Vous le créez sur cette page, avec votre pièce d'identité et votre RIB.<br />
          <b>Déjà un compte ?</b> Connectez-vous avec ce compte : Stripe peut reprendre vos informations. Un compte à part est ajouté
          pour rafals, l'ancien ne change pas.
        </li>
        <li><b>C'est relié tout seul.</b> Vous revenez ici. Dès que Stripe a vérifié vos informations, vos clients peuvent payer par carte.</li>
      </ol>
      <template v-if="etat.ouvert">
      <AppCase v-if="!etat.mandat_facturation_le" v-model="mandat" texte="J'accepte que rafals fasse mes factures à ma place, à mon nom (mandat de facturation). *" />
      <AppAlerte v-if="erreur">{{ erreur }}</AppAlerte>
      <div><AppBouton :occupe="envoiEnCours" @click="allerChezStripe">Activer le paiement par carte</AppBouton></div>
      </template>
    </template>
  </AppSection>
</template>

<style scoped>
.etapes {
  display: flex;
  flex-direction: column;
  gap: 10px;
  counter-reset: etape;
  font-size: 14px;
}
.etapes li {
  position: relative;
  padding-left: 34px;
  counter-increment: etape;
}
.etapes li::before {
  content: counter(etape);
  position: absolute;
  left: 0;
  top: 0;
  display: grid;
  place-items: center;
  width: 24px;
  height: 24px;
  border-radius: 50%;
  background: var(--accent-fort);
  color: #fff;
  font-size: 13px;
  font-weight: 700;
}
</style>
