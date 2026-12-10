<script setup lang="ts">
// « Mon entreprise › Tableau de bord » (lot 20.1) : l'essentiel de l'activité du prestataire en un coup d'œil.
// Un grand bandeau (encaissé ce mois-ci), 4 cartes de chiffres clés, l'évolution sur 12 mois, les informations
// importantes, la répartition des devis et l'activité récente. Chaque chiffre renvoie à la page qui le détaille :
// rien n'est en double. Règles : .doc/regles-metier/RM-ENTREPRISE-TABLEAU.md ; adresse : GET /api/moi/entreprise/tableau.
import { computed, onMounted, ref } from 'vue'
import { appelerServeur, messageErreur } from '../../api'
import {
  ICONE_EVENEMENT,
  type Serie,
  type TableauDeBord,
  depuis,
  eurosRonds,
  jourEtHeure,
  note,
  pluriel,
  texteEvolution,
} from '../../outils/entreprise_tableau'
import { montant } from '../../outils/paiements'
import AppAlerte from '../ui/AppAlerte.vue'
import AppIcone from '../ui/AppIcone.vue'
import AppSegment from '../ui/AppSegment.vue'
import GraphiqueBarres from './GraphiqueBarres.vue'
import GraphiqueRepartition from './GraphiqueRepartition.vue'
import TableauCarteChiffre from './TableauCarteChiffre.vue'

const emit = defineEmits<{ aller: [onglet: string] }>()

const tableau = ref<TableauDeBord | null>(null)
const erreur = ref('')
async function charger() {
  erreur.value = ''
  try {
    tableau.value = await appelerServeur<TableauDeBord>('/api/moi/entreprise/tableau')
  } catch (e) {
    erreur.value = messageErreur(e)
  }
}
onMounted(charger)

// ---------- Le bandeau ----------
// Comparé au mois d'avant à la même date (ex. le 8 décembre : du 1er au 8 novembre), pas au mois entier
const jourDuMois = Number(new Date().toLocaleDateString('fr-FR', { day: 'numeric', timeZone: 'Europe/Paris' }))
const periodeAvant = computed(() => {
  const mois = tableau.value?.mois_precedent ?? ''
  return `la même période de ${mois} (${jourDuMois === 1 ? 'le 1er' : `du 1er au ${jourDuMois}`})`
})
const comparaison = computed(() => {
  const t = tableau.value
  if (!t || t.evolution_pour_cent === null) return null
  return { texte: texteEvolution(t.evolution_pour_cent), hausse: t.evolution_pour_cent >= 0 }
})

// ---------- Les 4 cartes ----------
const cartes = computed(() => {
  const t = tableau.value
  if (!t) return []
  const prochain = t.prochain_rendez_vous
  return [
    {
      icone: 'devis', teinte: 'bleu', titre: 'Devis en attente', vers: '/devis?onglet=recus',
      valeur: String(t.devis_en_attente.nombre),
      detail: t.devis_en_attente.nombre ? `${montant(t.devis_en_attente.montant_centimes)} si tous sont acceptés` : 'Aucun devis sans réponse',
    },
    {
      icone: 'euro', teinte: 'orange', titre: 'À encaisser', vers: t.a_encaisser.nombre ? '/mon-agenda' : '/devis?onglet=paiements',
      valeur: montant(t.a_encaisser.montant_centimes),
      detail: t.a_encaisser.nombre ? `${pluriel(t.a_encaisser.nombre, 'prestation')} pas encore réglée${t.a_encaisser.nombre > 1 ? 's' : ''}` : 'Tout est réglé',
      puce: t.a_encaisser.nombre ? { texte: 'À suivre', etat: 'att' as const } : undefined,
    },
    {
      icone: 'agenda', teinte: 'vert', titre: 'Prochain rendez-vous', vers: '/mon-agenda',
      valeur: prochain ? jourEtHeure(prochain.debut).replace(/^./, (c) => c.toUpperCase()) : '—',
      detail: prochain ? `${prochain.titre} · ${prochain.client}` : 'Aucun rendez-vous prévu',
      puce: t.rendez_vous_semaine ? { texte: `${t.rendez_vous_semaine} cette semaine`, etat: 'ok' as const } : undefined,
    },
    {
      icone: 'etoile', teinte: 'violet', titre: 'Mes avis', vers: '/mes-avis-recus',
      valeur: t.note_moyenne_dixiemes === null ? '—' : `${note(t.note_moyenne_dixiemes)} / 5`,
      detail: t.nombre_avis ? `Moyenne de ${pluriel(t.nombre_avis, 'avis')}` : 'Pas encore d’avis',
    },
  ] as const
})

// ---------- Le graphique ----------
const vue = ref<'argent' | 'rendez_vous'>('argent')
const vues = [
  { valeur: 'argent' as const, texte: 'Encaissé' },
  { valeur: 'rendez_vous' as const, texte: 'Rendez-vous' },
]
const avecAilleurs = computed(() => !!tableau.value?.mois.some((m) => m.ailleurs_centimes > 0))
const series = computed<Serie[]>(() => {
  const mois = tableau.value?.mois ?? []
  if (vue.value === 'rendez_vous') return [{ cle: 'rdv', nom: 'Rendez-vous', couleur: 'var(--primaire)', valeurs: mois.map((m) => m.rendez_vous) }]
  const liste: Serie[] = [{ cle: 'rafals', nom: 'Sur rafals', couleur: 'var(--primaire)', valeurs: mois.map((m) => m.encaisse_centimes) }]
  if (avecAilleurs.value) liste.push({ cle: 'ailleurs', nom: 'Hors rafals', couleur: 'var(--accent)', valeurs: mois.map((m) => m.ailleurs_centimes) })
  return liste
})
const formater = computed(() => (vue.value === 'argent' ? montant : (n: number) => pluriel(n, 'rendez-vous')))
const formaterAxe = computed(() => (vue.value === 'argent' ? eurosRonds : (n: number) => (Number.isInteger(n) ? String(n) : '')))
const totalGraphique = computed(() => {
  const mois = tableau.value?.mois ?? []
  return vue.value === 'argent'
    ? `${eurosRonds(mois.reduce((s, m) => s + m.encaisse_centimes + m.ailleurs_centimes, 0))} en 12 mois`
    : `${pluriel(mois.reduce((s, m) => s + m.rendez_vous, 0), 'rendez-vous')} en 12 mois`
})

// ---------- Les devis ----------
const partsDevis = computed(() => {
  const d = tableau.value?.devis
  if (!d) return []
  return [
    { cle: 'acceptes', nom: 'Acceptés', couleur: 'var(--ok)', valeur: d.acceptes },
    { cle: 'attente', nom: 'En attente', couleur: 'var(--attente)', valeur: d.en_attente },
    { cle: 'refuses', nom: 'Refusés', couleur: 'var(--erreur)', valeur: d.refuses },
    { cle: 'sans_suite', nom: 'Expirés ou annulés', couleur: 'var(--neutre)', valeur: d.sans_suite },
  ]
})
const totalDevis = computed(() => partsDevis.value.reduce((s, p) => s + p.valeur, 0))
// Taux d'acceptation : parmi les devis qui ont eu une réponse (ceux en attente ne comptent pas encore)
const tauxAcceptation = computed(() => {
  const d = tableau.value?.devis
  const repondus = d ? d.acceptes + d.refuses + d.sans_suite : 0
  return d && repondus ? Math.round((d.acceptes * 100) / repondus) : null
})

const raccourcis = [
  { texte: 'Mes clients', icone: 'clients', onglet: 'clients' },
  { texte: 'À faire', icone: 'ok', onglet: 'taches' },
] as const
</script>

<template>
  <AppAlerte v-if="erreur">
    {{ erreur }}
    <button type="button" class="btn btn-2 btn-petit" @click="charger">Réessayer</button>
  </AppAlerte>

  <!-- Chargement : des cases grises qui respirent, à la place des vrais blocs -->
  <div v-else-if="!tableau" class="tb" aria-busy="true" aria-label="Chargement du tableau de bord">
    <div class="tb-attente" style="height: 170px" />
    <div class="tb-cartes"><div v-for="n in 4" :key="n" class="tb-attente" style="height: 118px" /></div>
    <div class="tb-attente" style="height: 300px" />
  </div>

  <div v-else class="tb">
    <!-- Le bandeau : ce qui a été encaissé ce mois-ci -->
    <section class="tb-bandeau">
      <div class="tb-bandeau-gauche">
        <span class="tb-sur">Encaissé en {{ tableau.mois_en_cours }}</span>
        <b class="tb-grand">{{ montant(tableau.encaisse_mois_centimes) }}</b>
        <span v-if="comparaison" class="tb-evolution">
          <span class="tb-fleche" :class="comparaison.hausse ? 'tb-hausse' : 'tb-baisse'">{{ comparaison.hausse ? '↗' : '↘' }} {{ comparaison.texte }}</span>
          comparé à {{ periodeAvant }}
        </span>
        <span v-else class="tb-evolution">Rien d’encaissé sur {{ periodeAvant }} : pas de comparaison</span>
      </div>
      <dl class="tb-bandeau-droite">
        <div><dt>En {{ tableau.annee }}</dt><dd>{{ montant(tableau.encaisse_annee_centimes) }}</dd></div>
        <div v-if="tableau.ailleurs_annee_centimes"><dt>Hors rafals en {{ tableau.annee }}</dt><dd>{{ montant(tableau.ailleurs_annee_centimes) }}</dd></div>
        <div v-if="tableau.versements_a_venir.nombre"><dt>Par carte, bientôt versé</dt><dd>{{ montant(tableau.versements_a_venir.montant_centimes) }}</dd></div>
      </dl>
      <div class="tb-raccourcis">
        <button v-for="r in raccourcis" :key="r.onglet" type="button" class="tb-raccourci" @click="emit('aller', r.onglet)">
          <AppIcone :nom="r.icone" class="size-4" />{{ r.texte }}
        </button>
        <button type="button" class="tb-raccourci" @click="emit('aller', 'documents:paiements')"><AppIcone nom="euro" class="size-4" />Paiements</button>
        <RouterLink to="/mon-agenda" class="tb-raccourci"><AppIcone nom="agenda" class="size-4" />Mon agenda</RouterLink>
      </div>
    </section>

    <!-- Les 4 chiffres clés -->
    <div class="tb-cartes">
      <TableauCarteChiffre v-for="c in cartes" :key="c.titre" v-bind="c" />
    </div>

    <!-- L'évolution sur 12 mois -->
    <section class="carte tb-bloc">
      <div class="tb-entete">
        <div>
          <h2>Évolution de mon activité</h2>
          <p class="doux petit">{{ totalGraphique }} · survolez une barre pour le détail</p>
        </div>
        <AppSegment v-model="vue" etiquette="Que montrer" :options="vues" en-ligne />
      </div>
      <ul v-if="series.length > 1" class="tb-legende">
        <li v-for="s in series" :key="s.cle"><i :style="{ background: s.couleur }" />{{ s.nom }}</li>
      </ul>
      <GraphiqueBarres
        :key="vue"
        :titre="vue === 'argent' ? 'Encaissé par mois' : 'Rendez-vous par mois'"
        :libelles="tableau.mois.map((m) => m.libelle)"
        :libelles-longs="tableau.mois.map((m) => m.libelle_long)"
        :series="series"
        :formater="formater"
        :formater-axe="formaterAxe"
      />
    </section>

    <div class="tb-deux">
      <!-- Informations importantes -->
      <section class="carte tb-bloc">
        <h2>À savoir</h2>
        <ul v-if="tableau.a_savoir.length" class="tb-infos">
          <li v-for="info in tableau.a_savoir" :key="info.texte">
            <RouterLink :to="info.lien" class="tb-info">
              <span class="tb-point" :class="`tb-${info.niveau}`" />
              <span class="tb-info-texte">{{ info.texte }}</span>
              <AppIcone nom="suite" class="size-4 doux" />
            </RouterLink>
          </li>
        </ul>
        <p v-else class="tb-calme"><AppIcone nom="ok" class="size-5" />Tout est à jour. Rien ne vous attend.</p>
      </section>

      <!-- Répartition des devis -->
      <section class="carte tb-bloc">
        <div class="tb-entete">
          <div>
            <h2>Mes devis</h2>
            <p class="doux petit">Envoyés ces 12 derniers mois</p>
          </div>
          <div v-if="tauxAcceptation !== null" class="tb-taux">
            <b>{{ tauxAcceptation }} %</b><span>acceptés</span>
          </div>
        </div>
        <GraphiqueRepartition v-if="totalDevis" titre="Mes devis des 12 derniers mois" :parts="partsDevis" />
        <p v-else class="doux">Aucun devis envoyé ces 12 derniers mois.</p>
        <RouterLink to="/devis?onglet=recus" class="btn btn-2 btn-petit tb-voir">Voir mes devis</RouterLink>
      </section>
    </div>

    <!-- Activité récente -->
    <section class="carte tb-bloc">
      <h2>Activité récente</h2>
      <ul v-if="tableau.recent.length" class="tb-recent">
        <li v-for="(e, i) in tableau.recent" :key="`${e.quand}-${i}`">
          <RouterLink :to="e.lien" class="tb-evenement">
            <span class="ico-rond tb-ico"><AppIcone :nom="ICONE_EVENEMENT[e.sorte]" class="size-5" /></span>
            <span class="tb-ev-texte"><b>{{ e.texte }}</b><span>{{ depuis(e.quand) }}</span></span>
            <span v-if="e.montant_centimes !== null" class="tb-montant" :class="{ 'tb-negatif': e.montant_centimes < 0 }">
              {{ montant(e.montant_centimes) }}
            </span>
          </RouterLink>
        </li>
      </ul>
      <p v-else class="doux">Rien pour l’instant : vos rendez-vous, devis, factures et avis s’afficheront ici.</p>
    </section>
  </div>
</template>

<style scoped>
.tb { display: flex; flex-direction: column; gap: 16px; }
.tb h2 { font-family: var(--police-titre); font-size: 18px; font-weight: 700; }
.tb-bloc { display: flex; flex-direction: column; gap: 14px; min-width: 0; }
.tb-entete { display: flex; flex-wrap: wrap; align-items: flex-start; justify-content: space-between; gap: 12px; }

/* Bandeau : dégradé du vert foncé au vert de rafals, deux formes douces en fond */
.tb-bandeau {
  position: relative; overflow: hidden; display: grid; grid-template-columns: 1fr auto; gap: 18px 24px; padding: 24px;
  border-radius: 18px; color: var(--sur-fonce); background: linear-gradient(135deg, var(--fonce) 0%, color-mix(in srgb, var(--fonce) 55%, var(--primaire)) 100%);
  box-shadow: var(--ombre-carte); animation: tb-entre 0.5s ease-out both;
}
.tb-bandeau::before, .tb-bandeau::after { content: ''; position: absolute; border-radius: 50%; pointer-events: none; }
.tb-bandeau::before { width: 260px; height: 260px; right: -70px; top: -110px; background: rgb(255 255 255 / 0.07); }
.tb-bandeau::after { width: 160px; height: 160px; right: 140px; bottom: -100px; background: rgb(224 119 58 / 0.18); }
.tb-bandeau > * { position: relative; z-index: 1; }
.tb-bandeau-gauche { display: flex; flex-direction: column; gap: 6px; min-width: 0; }
.tb-sur { color: var(--sur-fonce-doux); font-weight: 600; }
.tb-grand { font-family: var(--police-titre); font-size: clamp(34px, 6vw, 48px); font-weight: 800; line-height: 1.05; font-variant-numeric: tabular-nums; }
.tb-evolution { color: var(--sur-fonce-doux); font-size: 14px; }
.tb-fleche { display: inline-block; margin-right: 4px; padding: 2px 9px; border-radius: 999px; font-weight: 700; color: var(--sur-fonce); }
.tb-hausse { background: rgb(95 211 138 / 0.25); }
.tb-baisse { background: rgb(224 119 58 / 0.35); }
.tb-bandeau-droite { display: flex; flex-direction: column; gap: 10px; align-self: center; text-align: right; }
.tb-bandeau-droite dt { font-size: 13px; color: var(--sur-fonce-doux); }
.tb-bandeau-droite dd { font-weight: 700; font-size: 18px; font-variant-numeric: tabular-nums; }
.tb-raccourcis { grid-column: 1 / -1; display: flex; flex-wrap: wrap; gap: 8px; }
.tb-raccourci {
  display: inline-flex; align-items: center; gap: 6px; min-height: 38px; padding: 0 14px; border-radius: 999px; cursor: pointer;
  font-weight: 600; font-size: 14px; text-decoration: none; color: var(--sur-fonce);
  background: rgb(255 255 255 / 0.1); border: 1px solid rgb(255 255 255 / 0.22); transition: background 0.15s;
}
.tb-raccourci:hover, .tb-raccourci:focus-visible { background: rgb(255 255 255 / 0.2); }

.tb-cartes { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 12px; }
.tb-cartes > * { animation: tb-entre 0.5s ease-out both; }
.tb-cartes > :nth-child(2) { animation-delay: 60ms; }
.tb-cartes > :nth-child(3) { animation-delay: 120ms; }
.tb-cartes > :nth-child(4) { animation-delay: 180ms; }

.tb-legende { display: flex; flex-wrap: wrap; gap: 6px 16px; font-size: 14px; color: var(--texte-doux); }
.tb-legende li { display: flex; align-items: center; gap: 8px; }
.tb-legende i { width: 10px; height: 10px; border-radius: 3px; }

.tb-deux { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 16px; }
.tb-infos { display: flex; flex-direction: column; gap: 4px; }
.tb-info { display: flex; align-items: center; gap: 12px; min-height: 44px; padding: 8px 10px; border-radius: 12px; text-decoration: none; color: inherit; transition: background 0.15s; }
.tb-info:hover, .tb-info:focus-visible { background: var(--surface2); }
.tb-info-texte { flex: 1; min-width: 0; font-weight: 600; font-size: 15px; }
.tb-point { width: 10px; height: 10px; border-radius: 50%; flex: none; }
.tb-att { background: var(--attente); box-shadow: 0 0 0 4px var(--attente-doux); }
.tb-ok { background: var(--ok); box-shadow: 0 0 0 4px var(--ok-doux); }
.tb-neutre { background: var(--neutre); box-shadow: 0 0 0 4px var(--neutre-doux); }
.tb-calme { display: flex; align-items: center; gap: 10px; padding: 12px; border-radius: 12px; background: var(--ok-doux); color: var(--ok); font-weight: 600; }
.tb-taux { display: flex; flex-direction: column; align-items: flex-end; }
.tb-taux b { font-family: var(--police-titre); font-size: 26px; font-weight: 800; color: var(--ok); line-height: 1; }
.tb-taux span { font-size: 13px; color: var(--texte-doux); }
.tb-voir { align-self: flex-start; margin-top: auto; }

.tb-recent { display: flex; flex-direction: column; }
.tb-recent li + li { border-top: 1px solid var(--bord); }
.tb-evenement { display: flex; align-items: center; gap: 12px; padding: 10px 6px; border-radius: 12px; text-decoration: none; color: inherit; transition: background 0.15s; }
.tb-evenement:hover, .tb-evenement:focus-visible { background: var(--surface2); }
.tb-ico { width: 38px; height: 38px; border-radius: 12px; }
.tb-ev-texte { flex: 1; min-width: 0; }
.tb-ev-texte b { display: block; font-weight: 600; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.tb-ev-texte span { font-size: 13px; color: var(--texte-doux); }
.tb-montant { flex: none; font-weight: 700; font-variant-numeric: tabular-nums; color: var(--ok); }
.tb-negatif { color: var(--erreur); }

.tb-attente { border-radius: 18px; background: linear-gradient(90deg, var(--surface2), var(--bord), var(--surface2)); background-size: 200% 100%; animation: tb-respire 1.4s ease-in-out infinite; }

@keyframes tb-entre { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: none; } }
@keyframes tb-respire { from { background-position: 100% 0; } to { background-position: -100% 0; } }
@media (prefers-reduced-motion: reduce) { .tb-bandeau, .tb-cartes > *, .tb-attente { animation: none; } }
@media (max-width: 600px) {
  .tb-bandeau { grid-template-columns: 1fr; padding: 20px; }
  .tb-bandeau-droite { flex-direction: row; flex-wrap: wrap; gap: 8px 20px; text-align: left; }
}
</style>
