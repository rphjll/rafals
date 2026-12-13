<script setup lang="ts">
// Mon activité (.doc/ihm/RM-MON-ACTIVITE-IHM.md), identique à la grande maquette depuis le 10/11/2026 : les chiffres,
// la carte « Encaissé en 2026 » (prestataire), puis toutes les fonctions en tuiles rangées par groupe. Un prestataire en
// voit plus qu'un client. Une fonction pas encore construite a une tuile grisée « Bientôt ».
import { computed, ref, watch } from 'vue'
import { appelerServeur } from '../api'
import CarteAujourdhui from '../components/prestataire/CarteAujourdhui.vue'
import CarteBarreTva from '../components/prestataire/CarteBarreTva.vue'
import QuestionTvaSociete from '../components/prestataire/QuestionTvaSociete.vue'
import ChiffresActivite from '../components/prestataire/ChiffresActivite.vue'
import AppIcone from '../components/ui/AppIcone.vue'
import AppSquelette from '../components/ui/AppSquelette.vue'
import { useCompte } from '../composables/useCompte'
import { useConnexionRequise } from '../composables/useConnexionRequise'
import { useFormule } from '../composables/useFormule'
import { type ActiviteChiffree, GROUPES_ACTIVITE, adresseDe, fonctionsPour } from '../outils/activite'
import { ADRESSE_FORMULE } from '../outils/prestataires'

useConnexionRequise() // un visiteur est mené à « Se connecter », puis revient ici
const { compte } = useCompte()
// rafals gratuit : les tuiles prémium gardent leur place, avec 🔒, et mènent à « Paramètres › Ma formule » (RM-PAIEMENTS N15) ;
// prémium fermé (PREMIUM_OUVERT=false) : elles sont cachées (N19)
const { profilFormule, premium, premiumFerme, formuleConnue, aMonEntreprise, chargerFormule } = useFormule()

const prestataireId = computed(() => compte.value?.prestataire_id ?? null)
// « Mes avis reçus » (avis laissés sur moi comme client) : cachée chez un prestataire qui n'en a aucun (25/11/2026)
const sansAvisRecus = ref(true)
// Carte « Aujourd'hui » : [Payé…] seulement avec un SIRET vérifié, comme dans l'agenda (lu dans le même profil que la formule)
const siretVerifie = computed(() => profilFormule.value?.siret_statut === 'verifie')
// Prestataire : les tuiles attendent la formule, sinon elles s'affichent d'abord avec 🔒 puis se débloquent (11/12/2026)
// (serveur muet : on affiche quand même, une fois la demande finie)
const formuleEssayee = ref(false)
const tuilesPretes = computed(() => prestataireId.value === null || formuleConnue.value || formuleEssayee.value)
// Les chiffres du haut (RM-MON-ACTIVITE.md) : relus à chaque ouverture de la page ; sans eux, la page reste utilisable
const chiffres = ref<ActiviteChiffree | null>(null)
// Société (SARL, SAS…), 10/12/2026 : pas de déclaration URSSAF par rafals ni d'auto-entreprise à créer
const societe = computed(() => !!chiffres.value?.prestataire?.societe)
const TUILE_SOCIETE = { texte: 'Mes encaissements', detail: 'Le récapitulatif pour mon comptable' }
const groupes = computed(() =>
  GROUPES_ACTIVITE.map((groupe) => ({
    cle: groupe.cle,
    titre: prestataireId.value === null ? (groupe.titreClient ?? groupe.titre) : groupe.titre,
    tuiles: fonctionsPour(prestataireId.value, sansAvisRecus.value, aMonEntreprise.value)
      .filter((f) => f.groupe === groupe.cle && !(societe.value && f.cle === 'auto-entreprise'))
      .filter((f) => !(premiumFerme.value && f.premium))
      .map((f) => (societe.value && f.cle === 'urssaf' ? { ...f, ...TUILE_SOCIETE } : f))
      .map((f) => {
        const verrou = prestataireId.value !== null && !!f.premium && !premium.value
        return { fonction: f, verrou, adresse: verrou ? ADRESSE_FORMULE : adresseDe(f, prestataireId.value) }
      }),
  })).filter((groupe) => groupe.tuiles.length),
)

const pastilles = ref<Record<string, number>>({})
async function chargerChiffres() {
  try {
    chiffres.value = await appelerServeur<ActiviteChiffree>('/api/moi/activite')
  } catch {
    // serveur injoignable : les tuiles suffisent
  }
}
watch(
  compte,
  async (connecte) => {
    chiffres.value = null
    if (!connecte) return
    // Toutes les demandes partent en même temps (avant : l'une après l'autre, la formule en dernier)
    const nombre = (chemin: string) => appelerServeur<{ nombre: number }>(chemin).then((r) => r.nombre).catch(() => 0)
    await Promise.all([
      chargerChiffres(),
      // Pastille (RM-ALERTES) : nouveaux avis reçus
      nombre('/api/moi/avis-recus/non-vus').then((n) => (pastilles.value = { 'mes-avis-recus': n })),
      connecte.prestataire_id
        ? appelerServeur<unknown[]>('/api/moi/avis-recus').catch(() => []).then((avis) => (sansAvisRecus.value = avis.length === 0))
        : null,
      connecte.prestataire_id ? chargerFormule(connecte.prestataire_id, true).finally(() => (formuleEssayee.value = true)) : null,
    ])
  },
  { immediate: true },
)
</script>

<template>
  <div class="page">
    <div class="tete">
      <h1>Mon activité</h1>
      <p>Tout ce qui fait tourner votre activité, au même endroit.</p>
    </div>
    <template v-if="compte">
      <!-- Carte « Aujourd'hui » (prestataire, 25/11/2026) : ses rendez-vous du jour en 3 lignes au plus -->
      <CarteAujourdhui v-if="prestataireId !== null" :siret-verifie="siretVerifie" @maj="chargerChiffres" />
      <ChiffresActivite v-if="chiffres" :chiffres="chiffres" />
      <!-- Une société qui n'a pas encore dit si elle facture la TVA : la question, en gratuit comme en prémium (10/12/2026) -->
      <QuestionTvaSociete v-if="chiffres?.prestataire?.tva_a_choisir" @maj="chargerChiffres" />
      <!-- Encaissé dans l'année et barre de la TVA : auto-entreprise seulement (Raphael, 10/12/2026) -->
      <CarteBarreTva v-else-if="chiffres?.prestataire && premium && !societe" :chiffres="chiffres.prestataire" @maj="chargerChiffres" />

      <AppSquelette v-if="!tuilesPretes" forme="bloc" :nombre="2" hauteur="150px" etiquette="Chargement de vos outils" />
      <section v-for="groupe in tuilesPretes ? groupes : []" :key="groupe.cle" class="section">
        <h2>{{ groupe.titre }}</h2>
        <div class="tuiles">
          <template v-for="t in groupe.tuiles" :key="t.fonction.cle">
            <RouterLink v-if="t.adresse" class="tuile" :to="t.adresse">
              <span class="ico-rond"><AppIcone :nom="t.fonction.icone" /></span>
              <div><b>{{ t.fonction.texte }}</b><span class="d">{{ t.fonction.detail }}</span></div>
              <span
                v-if="t.verrou"
                class="puce p-neutre"
              ><AppIcone nom="cadenas" class="size-4" />Prémium</span>
              <span
                v-else-if="pastilles[t.fonction.cle]"
                class="badge"
                :aria-label="`${pastilles[t.fonction.cle]} nouveau${pastilles[t.fonction.cle] > 1 ? 'x' : ''}`"
              >{{ pastilles[t.fonction.cle] }}</span>
            </RouterLink>
            <div v-else class="tuile bientot" aria-disabled="true">
              <span class="ico-rond"><AppIcone :nom="t.fonction.icone" /></span>
              <div><b>{{ t.fonction.texte }}</b><span class="d">{{ t.fonction.detail }}</span></div>
              <span class="puce p-neutre">Bientôt</span>
            </div>
          </template>
        </div>
      </section>

      <div v-if="prestataireId === null" class="carte vide">
        <h3>Vous proposez vos services ?</h3>
        <p style="margin-top: 6px">Créez votre profil : les demandes des clients, l’agenda et les démarches s’ajoutent ici.</p>
        <RouterLink class="btn btn-1" to="/profil?proposer=1" style="margin-top: 14px">Proposer mes services</RouterLink>
      </div>
    </template>
  </div>
</template>
