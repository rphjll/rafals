<script setup lang="ts">
// Administration › Tableau de bord (.doc/ihm/RM-ADMINISTRATION-IHM.md ; RM-ADMINISTRATION.md, lot 6.2) : ce qui attend
// une décision (un bouton par onglet concerné), puis l'activité du mois et ce qui est en ligne en ce moment, puis les
// statistiques détaillées des 12 derniers mois (09/12/2026, décision de Claude : point 7 « ok »).
import { computed, onMounted, ref } from 'vue'
import { appelerServeur, messageErreur } from '../../api'
import { montant } from '../../outils/paiements'
import { noteLisible } from '../../outils/recherche'
import AppAlerte from '../ui/AppAlerte.vue'
import AppBouton from '../ui/AppBouton.vue'
import AppChiffre from '../ui/AppChiffre.vue'
import AppSection from '../ui/AppSection.vue'

interface TableauDeBord {
  a_traiter: Record<string, number>
  activite: {
    mois: string
    nouveaux_comptes: number
    prestataires_actifs: number
    demandes_ouvertes: number
    rendez_vous: number
    paiements: number
    paiements_centimes: number
    commission_centimes: number
    rembourses: number
  }
  douze_mois: {
    mois: string
    nouveaux_comptes: number
    nouveaux_prestataires: number
    demandes: number
    rendez_vous: number
    annules: number
    paiements_centimes: number
    commission_facturee_centimes: number
    avis: number
    note_moyenne: number | null
  }[]
}

const emit = defineEmits<{ aller: [onglet: string] }>()
const tableau = ref<TableauDeBord | null>(null)
const erreur = ref('')
onMounted(async () => {
  try {
    tableau.value = await appelerServeur<TableauDeBord>('/api/admin/tableau-de-bord')
  } catch (e) {
    erreur.value = messageErreur(e)
  }
})

// Le texte du bouton pour chaque onglet où quelque chose attend
const TEXTES: Record<string, [string, string]> = {
  accords: ['accord à vérifier', 'accords à vérifier'],
  absences: ['absence contestée', 'absences contestées'],
  devis: ['problème de devis', 'problèmes de devis'],
  propositions: ['proposition de métier', 'propositions de métiers'],
  signalements: ['signalement', 'signalements'],
}
const aTraiter = computed(() =>
  Object.entries(tableau.value?.a_traiter ?? {})
    .filter(([onglet, nombre]) => nombre > 0 && TEXTES[onglet])
    .map(([onglet, nombre]) => ({ onglet, texte: `${nombre} ${TEXTES[onglet]?.[nombre > 1 ? 1 : 0]}` })),
)
const NOMS_MOIS = ['Janvier', 'Février', 'Mars', 'Avril', 'Mai', 'Juin', 'Juillet', 'Août', 'Septembre', 'Octobre', 'Novembre', 'Décembre']
/** « 2026-12 » → « Décembre 2026 » */
function nomDuMois(cle: string): string {
  const [annee, mois] = cle.split('-')
  return `${NOMS_MOIS[Number(mois) - 1] ?? ''} ${annee ?? ''}`
}
const titreDuMois = computed(() => nomDuMois(tableau.value?.activite.mois ?? ''))
</script>

<template>
  <div class="flex flex-col gap-4">
    <AppAlerte v-if="erreur">{{ erreur }}</AppAlerte>
    <template v-if="tableau">
      <AppSection titre="À traiter">
        <div v-if="aTraiter.length" class="flex flex-wrap gap-2">
          <AppBouton v-for="t in aTraiter" :key="t.onglet" variante="secondaire" @click="emit('aller', t.onglet)">{{ t.texte }}</AppBouton>
        </div>
        <p v-else class="text-texte-doux">Rien à traiter pour l'instant.</p>
      </AppSection>
      <AppSection :titre="titreDuMois">
        <div class="grid grid-cols-[repeat(auto-fit,minmax(150px,1fr))] gap-2.5">
          <AppChiffre titre="Nouveaux comptes" :valeur="String(tableau.activite.nouveaux_comptes)" />
          <AppChiffre titre="Rendez-vous pris" :valeur="String(tableau.activite.rendez_vous)" />
          <AppChiffre titre="Paiements par carte" :valeur="String(tableau.activite.paiements)" :detail="montant(tableau.activite.paiements_centimes)" />
          <AppChiffre titre="Commission sur la carte" :valeur="montant(tableau.activite.commission_centimes)" detail="facturée le 1er du mois" />
          <AppChiffre titre="Remboursements" :valeur="String(tableau.activite.rembourses)" />
        </div>
        <h3 class="text-[17px] font-bold">En ce moment</h3>
        <div class="grid grid-cols-[repeat(auto-fit,minmax(150px,1fr))] gap-2.5">
          <AppChiffre titre="Prestataires actifs" :valeur="String(tableau.activite.prestataires_actifs)" />
          <AppChiffre titre="Demandes ouvertes" :valeur="String(tableau.activite.demandes_ouvertes)" />
        </div>
        <p class="text-[13.5px] text-texte-doux">
          Depuis le 1er du mois. Les paiements comptés sont ceux gardés (ni abandonnés, ni remboursés).
        </p>
      </AppSection>
      <AppSection titre="Les 12 derniers mois">
        <div class="overflow-x-auto">
          <table class="w-full border-collapse text-[14px]">
            <thead>
              <tr class="border-b border-bord text-left">
                <th class="px-1.5 py-2 font-semibold">Mois</th>
                <th class="px-1.5 py-2 text-right font-semibold">Nouveaux comptes</th>
                <th class="px-1.5 py-2 text-right font-semibold">Demandes</th>
                <th class="px-1.5 py-2 text-right font-semibold">Rendez-vous</th>
                <th class="px-1.5 py-2 text-right font-semibold">Payé par carte</th>
                <th class="px-1.5 py-2 text-right font-semibold">Commission facturée</th>
                <th class="px-1.5 py-2 text-right font-semibold">Avis</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="m in tableau.douze_mois" :key="m.mois" class="border-b border-bord">
                <td class="px-1.5 py-2">{{ nomDuMois(m.mois) }}</td>
                <td class="px-1.5 py-2 text-right tabular-nums">
                  {{ m.nouveaux_comptes }}<br /><span class="text-[13px] text-texte-doux">dont {{ m.nouveaux_prestataires }} prestataire{{ m.nouveaux_prestataires > 1 ? 's' : '' }}</span>
                </td>
                <td class="px-1.5 py-2 text-right tabular-nums">{{ m.demandes }}</td>
                <td class="px-1.5 py-2 text-right tabular-nums">
                  {{ m.rendez_vous }}<br /><span class="text-[13px] text-texte-doux">{{ m.annules }} annulé{{ m.annules > 1 ? 's' : '' }}</span>
                </td>
                <td class="px-1.5 py-2 text-right tabular-nums">{{ montant(m.paiements_centimes) }}</td>
                <td class="px-1.5 py-2 text-right tabular-nums">{{ montant(m.commission_facturee_centimes) }}</td>
                <td class="px-1.5 py-2 text-right tabular-nums">
                  {{ m.avis }}<br /><span v-if="m.note_moyenne !== null" class="text-[13px] text-texte-doux">{{ noteLisible(m.note_moyenne) }} ★</span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
        <p class="text-[13.5px] text-texte-doux">
          Le plus récent en haut, mois en cours compris. « Commission facturée » : les factures de commission faites le 1er
          de ce mois-là (elles portent sur le mois d'avant).
        </p>
      </AppSection>
    </template>
  </div>
</template>
