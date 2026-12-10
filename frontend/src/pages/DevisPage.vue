<script setup lang="ts">
// Porte-monnaie, avant « Devis et factures » (.doc/ihm/RM-DEVIS-IHM.md ; RM-DEVIS.md) : « Mes demandes de devis » (client), « Devis reçus » pour un
// prestataire, et « Factures » (l'ancienne page « Mes factures », réunie ici le 25/11/2026). Retour de la page de paiement de Stripe (?devis=…&paiement=fait|annule) : arrhes ou solde.
import EnteteActivite from '../components/EnteteActivite.vue'
import { computed, onMounted, onUnmounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import OngletDevisRecus from '../components/devis/OngletDevisRecus.vue'
import OngletMesDemandes from '../components/devis/OngletMesDemandes.vue'
import CartePaiements from '../components/compte/CartePaiements.vue'
import ListeFactures from '../components/factures/ListeFactures.vue'
import OngletPaiements from '../components/porte-monnaie/OngletPaiements.vue'
import AppAlerte from '../components/ui/AppAlerte.vue'
import AppBouton from '../components/ui/AppBouton.vue'
import AppCarte from '../components/ui/AppCarte.vue'
import AppOnglets from '../components/ui/AppOnglets.vue'
import { useCompte } from '../composables/useCompte'
import { useDevis } from '../composables/useDevis'
import { useFormule } from '../composables/useFormule'
import { ongletEntreprise } from '../outils/devis'

const route = useRoute()
const routeur = useRouter()
const { compte, chargementFait } = useCompte()
const onglet = ref(typeof route.query.onglet === 'string' ? route.query.onglet : 'demandes')
const { mesDemandes, recues, profil, erreur, charger: chargerDevis, compteurs } = useDevis()
const charger = () => chargerDevis(!!compte.value?.prestataire_id)

// 10/12/2026 (Raphael : « le porte monai ne doit plus exister pour les siret UNIQUEMENT ») : SIRET vérifié + prémium →
// tout est dans « Mon entreprise ». Les anciens liens (/devis?onglet=factures…) y mènent. Retour de Stripe : on reste ici.
const { aMonEntreprise, chargerFormule } = useFormule()
async function versMonEntreprise() {
  if (!compte.value?.prestataire_id || route.query.paiement) return
  await chargerFormule(compte.value.prestataire_id)
  if (aMonEntreprise.value) routeur.replace({ path: '/mon-entreprise', query: ongletEntreprise(String(route.query.onglet ?? '')) })
}
onMounted(versMonEntreprise)
watch(compte, versMonEntreprise)
onMounted(charger)
watch(compte, charger)

// « Porte-monnaie » depuis le 26/11/2026 (Raphael : « tu vas l'aler porte monaie ») : les paiements (venus de
// « Mon agenda »), les devis et les factures. Le prestataire voit d'abord ce qu'il a encaissé.
const onglets = computed(() =>
  compte.value?.prestataire_id
    ? [{ id: 'paiements', texte: 'Paiements' }, { id: 'recus', texte: 'Devis reçus' }, { id: 'demandes', texte: 'Mes demandes de devis' },
       // Sans SIRET : pas de facture à lui, mais ses reçus de paiement (10/12/2026)
       { id: 'factures', texte: profil.value && profil.value.siret_statut !== 'verifie' ? 'Reçus et factures' : 'Factures' }]
    : [{ id: 'demandes', texte: 'Mes demandes de devis' }, { id: 'paiements', texte: 'Paiements' }, { id: 'factures', texte: 'Factures' }],
)
// ---------- Retour de la page de paiement de Stripe ----------
const retourPaiement = ref<{ etat: 'ok' | 'attente'; texte: string } | null>(null)
let relecture: ReturnType<typeof setTimeout> | undefined
async function suivrePaiement(devisId: number, essais = 0) {
  await charger()
  const devis = mesDemandes.value?.find((d) => d.devis?.id === devisId)?.devis
  const enCours = devis && (devis.arrhes_paiement === 'a_payer' || devis.solde_paiement === 'a_payer')
  if (enCours && essais < 15) {
    retourPaiement.value = { etat: 'attente', texte: 'Paiement en cours de confirmation…' }
    relecture = setTimeout(() => suivrePaiement(devisId, essais + 1), 2000)
    return
  }
  if (devis?.statut === 'paye') retourPaiement.value = { etat: 'ok', texte: 'Solde payé : merci !' }
  else if (devis?.statut === 'accepte') retourPaiement.value = { etat: 'ok', texte: 'Arrhes payées : devis accepté.' }
  else retourPaiement.value = { etat: 'attente', texte: "Le paiement n'est pas encore confirmé : actualisez la page dans quelques minutes." }
}
onMounted(() => {
  const devisId = Number(route.query.devis)
  if (!devisId || !route.query.paiement) return
  if (route.query.paiement === 'fait') suivrePaiement(devisId)
  else retourPaiement.value = { etat: 'attente', texte: "Paiement non terminé : rien n'a été pris. Vous pouvez recommencer dans 30 minutes au plus tard." }
  routeur.replace({ query: {} })
})
onUnmounted(() => clearTimeout(relecture))
</script>

<template>
  <AppCarte v-if="chargementFait && !compte" titre="Mes devis" intro="Connectez-vous pour voir vos devis.">
    <AppBouton pleine-largeur @click="routeur.push({ path: '/connexion', query: { retour: '/devis' } })">Se connecter</AppBouton>
  </AppCarte>

  <div v-else-if="compte" class="page">
    <EnteteActivite titre="Porte-monnaie" texte="Vos paiements, vos devis et vos factures, au même endroit." />
    <AppOnglets v-model="onglet" :onglets="onglets" :compteurs="compteurs" />
    <AppAlerte v-if="erreur">{{ erreur }}</AppAlerte>
    <AppAlerte v-if="retourPaiement" :etat="retourPaiement.etat">{{ retourPaiement.texte }}</AppAlerte>
    <ListeFactures v-if="onglet === 'factures' && (!compte.prestataire_id || profil)" :prestataire="!!compte.prestataire_id" :sans-siret="profil?.siret_statut !== 'verifie'" />
    <template v-else-if="onglet === 'paiements'">
      <OngletPaiements v-if="compte.prestataire_id" />
      <CartePaiements v-else dans-onglet />
    </template>
    <template v-else-if="mesDemandes">
      <OngletDevisRecus
        v-if="onglet === 'recus'"
        :demandes="recues"
        :facture-tva="profil?.facture_tva ?? false"
        :nom-prestataire="profil?.nom_affiche ?? ''"
        @maj="charger"
      />
      <OngletMesDemandes v-else :demandes="mesDemandes" @maj="charger" />
    </template>
  </div>
</template>
