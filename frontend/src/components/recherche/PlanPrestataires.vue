<script setup lang="ts">
// Plan de « Trouver un prestataire » (cahier des charges de Raphael du 26/11/2026, § 4 à 8). Bibliothèques Leaflet et
// Leaflet.markercluster (libres, sans clé) ; fond OpenStreetMap, assombri par le navigateur quand le site est en thème
// sombre (API-EXTERNES.md § 3 ; CARTO, essayé le 26/11/2026, demande maintenant une clé).
// - « Vous » : point bleu qui pulse (la ville cherchée, ou ma position après [Me localiser]).
// - Une étiquette par prestataire : le dessin de son métier et son prix de l'heure ([🔧 45 €/h]) ; bordure verte = professionnel,
//   gris clair = particulier. Particulier : position déjà décalée de 300 à 500 m par le serveur ; zoomé fort (15 et
//   plus), son épingle devient un cercle de zone.
// - Épingles qui se touchent → bulle verte avec un chiffre ; clic → zoom jusqu'à les séparer ; au même endroit → éventail.
// - Lien avec la liste : `survol` (carte survolée dans la liste) allume l'épingle ou sa bulle, et 300 ms plus tard
//   fait glisser la carte si elle est hors de l'écran ; voler(id) (clic dans la liste) zoome jusqu'à lui et ouvre sa
//   bulle d'aperçu ; survoler / cliquer une épingle prévient la page (« survol », « choisir »).
// - Déplacée à la main → [Rechercher dans cette zone] (ou tout de suite si « Mettre à jour en déplaçant la carte »).
import AppChargement from '../ui/AppChargement.vue'
import L from 'leaflet'
import 'leaflet/dist/leaflet.css'
import 'leaflet.markercluster/dist/MarkerCluster.css'
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { couleurDe, initialeDe } from '../../outils/noms'
import { tracePicto } from '../../outils/pictos'
import { euros } from '../../outils/prix'
import { noteLisible } from '../../outils/recherche'
import { type CarteAutour, type MetierDeLaCarte, kilometres, moinsDAnimations } from '../../outils/trouver'

const props = defineProps<{
  centre: { nom: string; latitude: number; longitude: number }
  points: CarteAutour[]
  /** Le métier écrit pour chacun (celui du service choisi) */
  metierDe: Record<number, MetierDeLaCarte>
  survol: number | null
  choisi: number | null
  /** Rayon du filtre Distance (km), 0 = aucun cercle */
  rayonKm: number
  chargement: boolean
  /** Téléphone : pas de bulle d'aperçu sur la carte, la page montre un panneau en bas */
  telephone: boolean
  /** La liste ne montre que la zone de la carte */
  zoneActive: boolean
}>()
const emit = defineEmits<{
  survol: [id: number | null]
  choisir: [id: number | null]
  ouvrir: [id: number]
  favori: [id: number]
  zone: [limites: L.LatLngBounds]
}>()

const ZOOM_ZONE = 15 // à partir de là, un particulier est montré par un cercle de zone
const RAYON_ZONE_M = 450
const ZOOM_SURVOL = 14 // zoom d'arrivée au survol d'une carte de la liste (au moins celui-là)
const DUREE_VOL = 1.2 // secondes : recul, trajet et rezoom
const zoneCarte = ref<HTMLElement | null>(null)
const enPanne = ref(false)
const bouge = ref(false) // déplacée à la main : [Rechercher dans cette zone]
const auto = ref(false) // « Mettre à jour en déplaçant la carte »
const localisation = ref(false)

let plan: L.Map | null = null
let fond: L.TileLayer | null = null
let grappes: L.MarkerClusterGroup | null = null
let vous: L.Marker | null = null
let cercle: L.Circle | null = null
const epingles = new Map<number, L.Marker>()
let allumee: HTMLElement | null = null
let devant: L.Marker | null = null // l'épingle passée au premier plan
let minuteurGlisse: number | undefined
let actionUtilisateur = 0 // dernier geste sur la carte (souris, molette, doigt, clavier)
let premierCadrage = true
let bulleOuverte: L.Popup | null = null // pour ne pas confondre « fermée » et « remplacée par une autre »
const doux = () => !moinsDAnimations()

// ---------- Fond de carte ----------
// Images d'OpenStreetMap (gratuites, sans clé). Thème sombre : la classe « rafals-fond » les assombrit (style.css),
// sans rien demander de plus au serveur d'images ; le changement de thème suit tout seul (classe « sombre » de la page).
function poserFond() {
  if (!plan || fond) return
  fond = L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
    maxZoom: 19,
    className: 'rafals-fond',
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">OpenStreetMap</a>',
  }).addTo(plan)
}

// ---------- Épingles ----------
// Étiquette de l'épingle (demande de Raphael du 26/11/2026) : le dessin du métier montré et son prix de l'heure,
// ex. [🔧 45 €/h]. Métier montré : le principal, sauf si la recherche ou le service choisi vise un de ses métiers
// secondaires (ex. « plombier » tapé → le dessin et le prix de Plombier, même si son principal est Électricien).
// Sans prix : le dessin seul. Aucun texte saisi par quelqu'un dans ce HTML (dessins et chiffres) : rien à échapper.
function svgPicto(code: string) {
  return `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${tracePicto(code)}"/></svg>`
}
function etiquette(p: CarteAutour): string {
  const metier = props.metierDe[p.prestataire_id] ?? p.metiers[0]
  // « 45 €/h » sans retour à la ligne entre 45 et € (espace insécable)
  const prix = metier?.prix_centimes ? `<b>${euros(metier.prix_centimes).replace(' ', '&nbsp;')}/h</b>` : ''
  return `<div class="rafals-etiquette ${p.siret_verifie ? 'pro' : 'part'}${prix ? '' : ' seul'}">${svgPicto(metier?.dossier_code ?? '')}${prix}</div>`
}
function iconeEpingle(p: CarteAutour): L.DivIcon {
  // Taille libre (elle dépend du prix) : la pointe sous l'étiquette est posée sur l'emplacement par le style
  return L.divIcon({ className: 'rafals-ep-boite', html: etiquette(p), iconSize: undefined, iconAnchor: [0, 0] })
}
// Cercle de zone d'un particulier, à la bonne taille pour le zoom (environ 450 m de rayon), l'étiquette au milieu
function iconeZone(p: CarteAutour, zoom: number): L.DivIcon {
  const metresParPixel = (156543.03 * Math.cos((p.latitude * Math.PI) / 180)) / 2 ** zoom
  const diametre = Math.round((2 * RAYON_ZONE_M) / metresParPixel)
  return L.divIcon({
    className: 'rafals-ep-boite',
    html: `<div class="rafals-zone" style="width:${diametre}px;height:${diametre}px">${etiquette(p)}</div>`,
    iconSize: [diametre, diametre],
    iconAnchor: [diametre / 2, diametre / 2],
  })
}
function icone(p: CarteAutour): L.DivIcon {
  return p.zone && plan && plan.getZoom() >= ZOOM_ZONE ? iconeZone(p, plan.getZoom()) : iconeEpingle(p)
}

function creerEpingle(p: CarteAutour): L.Marker {
  const m = L.marker([p.latitude, p.longitude], {
    icon: icone(p),
    title: `${p.nom_affiche} · ${props.metierDe[p.prestataire_id]?.nom ?? ''}`,
    alt: p.nom_affiche,
    riseOnHover: true,
    keyboard: true,
  })
  m.on('click', () => {
    emit('choisir', p.prestataire_id)
    if (!props.telephone) ouvrirBulle(p.prestataire_id)
  })
  m.on('mouseover', () => emit('survol', p.prestataire_id))
  m.on('mouseout', () => emit('survol', null))
  // Apparition en grandissant (aussi quand une bulle se sépare en zoomant)
  m.on('add', () => {
    const el = m.getElement()
    if (!el || !doux()) return
    el.classList.add('neuf')
    window.setTimeout(() => el.classList.remove('neuf'), 400)
  })
  return m
}

function pointDe(id: number) {
  return props.points.find((p) => p.prestataire_id === id)
}

// Les épingles suivent la liste : celles qui partent rétrécissent, les nouvelles grandissent
function dessiner() {
  if (!plan || !grappes) return
  const voulus = new Set(props.points.map((p) => p.prestataire_id))
  const partants: L.Marker[] = []
  for (const [id, m] of epingles) {
    if (!voulus.has(id)) {
      partants.push(m)
      epingles.delete(id)
      m.getElement()?.classList.add('sort')
    }
  }
  if (partants.length) {
    const g = grappes
    window.setTimeout(() => g.removeLayers(partants), doux() ? 180 : 0)
  }
  const nouveaux: L.Marker[] = []
  for (const p of props.points) {
    const m = epingles.get(p.prestataire_id)
    if (m) {
      m.setIcon(icone(p)) // le service choisi a pu changer le dessin
      m.options.title = `${p.nom_affiche} · ${props.metierDe[p.prestataire_id]?.nom ?? ''}`
    } else {
      const n = creerEpingle(p)
      epingles.set(p.prestataire_id, n)
      nouveaux.push(n)
    }
  }
  if (nouveaux.length) grappes.addLayers(nouveaux)
  if (bulleOuverte && props.choisi !== null) {
    if (voulus.has(props.choisi)) ouvrirBulle(props.choisi)
    else plan.closePopup()
  }
  allumer()
}

// Zoom fort : les particuliers passent en cercle de zone (et reviennent en épingle en dézoomant)
function changerZoom() {
  for (const [id, m] of epingles) {
    const p = pointDe(id)
    if (p?.zone) m.setIcon(icone(p))
  }
  grappes?.refreshClusters()
  allumer()
}

// ---------- Survol depuis la liste ----------
function allumer() {
  allumee?.classList.remove('on')
  allumee = null
  devant?.setZIndexOffset(0)
  devant = null
  window.clearTimeout(minuteurGlisse)
  const id = props.survol ?? props.choisi
  if (id === null || !grappes || !plan) return
  const m = epingles.get(id)
  if (!m) return
  const parent = grappes.getVisibleParent(m) as L.Marker | null
  const el = parent?.getElement() ?? null
  if (el) {
    el.classList.add('on')
    allumee = el
    if (parent === m) {
      m.setZIndexOffset(1000)
      devant = m
    }
  }
  if (props.survol === null) return
  // Pas déjà au milieu de la carte : après 300 ms (pas d'agitation au survol rapide), la carte « vole » jusqu'à lui :
  // elle recule (dézoome), file vers lui, puis rezoome (demande de Raphael du 26/11/2026). Zoom d'arrivée : celui
  // d'avant, au moins 14 (on voit la rue). Elle ne revient pas en arrière quand la souris s'en va.
  const ici = m.getLatLng()
  minuteurGlisse = window.setTimeout(() => {
    if (!plan || props.survol !== id || plan.getBounds().pad(-0.3).contains(ici)) return
    const zoom = Math.max(plan.getZoom(), ZOOM_SURVOL)
    programme(() => {
      if (!doux()) return plan!.setView(ici, zoom)
      // En deux temps, pour que le recul se voie même sur une petite distance :
      // 1) recul de 2 crans vers le point à mi-chemin ; 2) rezoom sur le prestataire
      const depart = plan!.getCenter()
      const milieu = L.latLng((depart.lat + ici.lat) / 2, (depart.lng + ici.lng) / 2)
      const recul = Math.max(10, Math.min(plan!.getZoom(), zoom) - 2)
      plan!.flyTo(milieu, recul, { duration: DUREE_VOL * 0.45 })
      plan!.once('moveend', () => {
        if (!plan || props.survol !== id) return // la souris est déjà sur une autre carte : son vol a pris la place
        programme(() => plan!.flyTo(ici, zoom, { duration: DUREE_VOL * 0.55 }))
        plan.once('moveend', allumer) // les bulles de regroupement ont pu changer : on rallume la bonne
      })
    })
  }, 300)
}
function sauter(id: number | null) {
  if (id === null || !grappes) return
  const m = epingles.get(id)
  const el = m && grappes.getVisibleParent(m) === m ? m.getElement() : null
  if (!el || !doux()) return
  el.classList.remove('saute')
  void el.offsetWidth // relance l'animation
  el.classList.add('saute')
}

// ---------- Bulle d'aperçu ----------
function bulle(p: CarteAutour): HTMLElement {
  const metier = props.metierDe[p.prestataire_id]
  const racine = document.createElement('div')
  racine.className = 'rafals-apercu'
  const haut = document.createElement('div')
  haut.className = 'ap-haut'
  if (p.a_une_photo) {
    const img = document.createElement('img')
    img.src = `/api/prestataires/${p.prestataire_id}/photo`
    img.alt = ''
    haut.append(img)
  } else {
    const rond = document.createElement('span') // le même rond que dans la liste
    rond.className = 'ap-rond'
    rond.style.background = couleurDe(p.nom_affiche)
    rond.textContent = initialeDe(p.nom_affiche)
    haut.append(rond)
  }
  const textes = document.createElement('div')
  const nom = document.createElement('b')
  nom.textContent = p.nom_affiche // texte saisi par le prestataire : jamais en HTML
  const ligne = document.createElement('span')
  ligne.textContent = `${metier?.nom ?? ''} · ${p.ville}, ${kilometres(p.distance_km)}`
  textes.append(nom, ligne)
  haut.append(textes)
  const note = document.createElement('div')
  note.className = 'ap-note'
  note.textContent = p.nouveau ? 'Nouveau sur rafals' : `★ ${noteLisible(p.note ?? 0)} (${p.nombre_avis} avis)`
  if (p.nouveau) note.classList.add('nouveau')
  const badge = document.createElement('span')
  badge.className = `ap-badge ${p.siret_verifie ? 'pro' : 'part'}`
  badge.textContent = p.siret_verifie ? '✓ Professionnel' : 'Particulier, non professionnel'
  const boutons = document.createElement('div')
  boutons.className = 'ap-boutons'
  const voir = document.createElement('button')
  voir.type = 'button'
  voir.className = 'btn btn-petit'
  voir.textContent = 'Voir le profil'
  voir.addEventListener('click', () => emit('ouvrir', p.prestataire_id))
  const coeur = document.createElement('button')
  coeur.type = 'button'
  coeur.className = `tp-coeur${p.abonne ? ' plein' : ''}`
  coeur.setAttribute('aria-pressed', String(p.abonne))
  coeur.setAttribute('aria-label', p.abonne ? `Ne plus suivre ${p.nom_affiche}` : `Suivre ${p.nom_affiche}`)
  coeur.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 20.5s-7.5-4.6-7.5-10.2A4.3 4.3 0 0112 7.6a4.3 4.3 0 017.5 2.7c0 5.6-7.5 10.2-7.5 10.2z"/></svg>'
  coeur.addEventListener('click', () => emit('favori', p.prestataire_id))
  boutons.append(voir, coeur)
  racine.append(haut, note, badge, boutons)
  return racine
}
function ouvrirBulle(id: number) {
  const p = pointDe(id)
  const m = epingles.get(id)
  if (!plan || !p || !m) return
  actionUtilisateur = 0 // le petit glissement pour montrer la bulle n'est pas un geste
  bulleOuverte = L.popup({ offset: [0, -18], closeButton: true, autoPanPadding: [40, 40], className: 'rafals-bulle', maxWidth: 280 })
    .setLatLng(m.getLatLng())
    .setContent(bulle(p))
  bulleOuverte.openOn(plan)
}

/** Clic sur une carte de la liste : la carte vole jusqu'au prestataire en zoomant, puis ouvre sa bulle d'aperçu. */
function voler(id: number) {
  const m = epingles.get(id)
  if (!plan || !grappes || !m) return
  const cible = Math.max(plan.getZoom(), 15)
  const fini = () => {
    if (props.telephone) return
    // Encore dans une bulle (même adresse) : l'éventail s'ouvre, puis la bulle d'aperçu
    grappes!.zoomToShowLayer(m, () => ouvrirBulle(id))
  }
  programme(() => {
    if (doux()) {
      plan!.flyTo(m.getLatLng(), cible, { duration: 0.9 })
      plan!.once('moveend', fini)
    } else {
      plan!.setView(m.getLatLng(), cible)
      fini()
    }
  })
}

// ---------- Cadrage ----------
function programme(deplacer: () => void) {
  actionUtilisateur = 0 // ce mouvement-là ne compte pas comme un geste
  deplacer()
}
function toutVoir() {
  if (!plan) return
  const lieux: L.LatLngExpression[] = [[props.centre.latitude, props.centre.longitude], ...props.points.map((p): L.LatLngTuple => [p.latitude, p.longitude])]
  const limites = cercle ? cercle.getBounds() : L.latLngBounds(lieux)
  bouge.value = false
  programme(() => {
    if (lieux.length === 1 && !cercle) plan!.setView(lieux[0], 13, { animate: doux() })
    else plan!.fitBounds(limites, { padding: [50, 50], maxZoom: 15, animate: doux() })
  })
}
function poserCercle() {
  cercle?.remove()
  cercle = null
  if (!plan || !props.rayonKm) return
  cercle = L.circle([props.centre.latitude, props.centre.longitude], {
    radius: props.rayonKm * 1000,
    className: 'rafals-rayon',
    interactive: false,
  }).addTo(plan)
}

function meLocaliser() {
  if (!plan) return
  const versLaVille = () => {
    // Position refusée ou introuvable : on reste simplement sur la ville choisie, sans message effrayant
    localisation.value = false
    programme(() => (doux() ? plan!.flyTo([props.centre.latitude, props.centre.longitude], 13, { duration: 0.9 }) : plan!.setView([props.centre.latitude, props.centre.longitude], 13)))
  }
  if (!navigator.geolocation) return versLaVille()
  localisation.value = true
  navigator.geolocation.getCurrentPosition(
    (pos) => {
      localisation.value = false
      const ici: L.LatLngTuple = [pos.coords.latitude, pos.coords.longitude]
      vous?.setLatLng(ici)
      programme(() => (doux() ? plan!.flyTo(ici, 14, { duration: 1.1 }) : plan!.setView(ici, 14)))
    },
    versLaVille,
    { timeout: 8000, maximumAge: 300000 },
  )
}

function rechercherIci() {
  if (!plan) return
  bouge.value = false
  emit('zone', plan.getBounds())
}

// ---------- Démarrage ----------
let observateurTaille: ResizeObserver | null = null
function echap(e: KeyboardEvent) {
  if (e.key === 'Escape' && plan && bulleOuverte) plan.closePopup()
}

onMounted(async () => {
  if (!zoneCarte.value) return
  try {
    // Leaflet.markercluster s'accroche à la variable globale « L » : on la pose avant de le charger
    ;(window as unknown as { L: typeof L }).L = L
    await import('leaflet.markercluster')
    plan = L.map(zoneCarte.value, { zoomControl: true, maxZoom: 19, zoomSnap: 0.5 })
    poserFond()
    grappes = L.markerClusterGroup({
      showCoverageOnHover: false,
      spiderfyOnMaxZoom: true,
      maxClusterRadius: 48,
      animate: doux(),
      iconCreateFunction: (c) =>
        L.divIcon({ className: 'rafals-ep-boite', html: `<div class="rafals-grappe"><span>${c.getChildCount()}</span></div>`, iconSize: [46, 46], iconAnchor: [23, 23] }),
    })
    // Bulle survolée → les cartes de la liste ne s'allument pas une par une (trop d'agitation) : rien à faire ici
    plan.addLayer(grappes)
    grappes.on('animationend', allumer)
    vous = L.marker([props.centre.latitude, props.centre.longitude], {
      icon: L.divIcon({ className: 'rafals-vous', html: '<i></i><span>Vous</span>', iconSize: [60, 44], iconAnchor: [30, 11] }),
      interactive: false,
      keyboard: false,
      zIndexOffset: -100,
    }).addTo(plan)
    plan.setView([props.centre.latitude, props.centre.longitude], 13)
    poserCercle()
    dessiner()
    if (props.points.length) {
      toutVoir()
      premierCadrage = false
    }

    // Gestes de l'utilisateur : ce qui suit (moveend) est un déplacement « à la main »
    const geste = () => (actionUtilisateur = Date.now())
    for (const ev of ['pointerdown', 'wheel', 'keydown', 'touchstart']) zoneCarte.value.addEventListener(ev, geste, { passive: true })
    plan.on('moveend', () => {
      if (Date.now() - actionUtilisateur > 1500) return
      actionUtilisateur = 0
      if (auto.value) emit('zone', plan!.getBounds())
      else bouge.value = true
    })
    plan.on('zoomend', changerZoom)
    plan.on('click', () => emit('choisir', null)) // clic ailleurs : la sélection s'en va
    plan.on('popupclose', (e) => {
      if (e.popup !== bulleOuverte) return // remplacée par la bulle d'un autre prestataire
      bulleOuverte = null
      emit('choisir', null)
    })

    observateurTaille = new ResizeObserver(() => plan?.invalidateSize())
    observateurTaille.observe(zoneCarte.value)
    document.addEventListener('keydown', echap)
  } catch {
    enPanne.value = true // pas d'internet, bibliothèque absente : la liste marche quand même
  }
})
onBeforeUnmount(() => {
  window.clearTimeout(minuteurGlisse)
  observateurTaille?.disconnect()
  document.removeEventListener('keydown', echap)
  plan?.remove()
  plan = null
})

// ---------- Réactions aux changements de la page ----------
watch(() => props.points, () => {
  dessiner()
  if (premierCadrage && props.points.length) {
    premierCadrage = false
    toutVoir()
  }
})
watch(() => props.survol, (id) => {
  allumer()
  sauter(id)
})
watch(() => props.choisi, (id) => {
  allumer()
  if (id === null && plan && bulleOuverte) plan.closePopup()
})
watch(() => props.rayonKm, () => {
  poserCercle()
  toutVoir()
})
// Nouvelle ville : la carte s'y déplace en douceur, puis se recadre quand la liste arrive
watch(() => [props.centre.latitude, props.centre.longitude], () => {
  if (!plan) return
  vous?.setLatLng([props.centre.latitude, props.centre.longitude])
  poserCercle()
  premierCadrage = true
  programme(() => (doux() ? plan!.flyTo([props.centre.latitude, props.centre.longitude], 13, { duration: 1 }) : plan!.setView([props.centre.latitude, props.centre.longitude], 13)))
})
watch(() => props.zoneActive, (actif) => {
  if (!actif) bouge.value = false
})

defineExpose({ voler, toutVoir })
</script>

<template>
  <div class="plan" role="region" :aria-label="`Plan des prestataires autour de ${centre.nom}`">
    <div ref="zoneCarte" class="zone"></div>
    <p v-if="enPanne" class="tp-plan-panne">La carte ne peut pas s’afficher pour l’instant. La liste fonctionne normalement.</p>
    <template v-else>
      <div class="tp-plan-outils">
        <button type="button" @click="toutVoir">Tout voir</button>
        <button type="button" :disabled="localisation" @click="meLocaliser">
          <AppChargement v-if="localisation" taille="petit" texte="Recherche" />
          <template v-else>
            <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 19a7 7 0 100-14 7 7 0 000 14zM12 15a3 3 0 100-6 3 3 0 000 6zM12 2v3M12 19v3M2 12h3M19 12h3" /></svg>
            Me localiser
          </template>
        </button>
      </div>
      <Transition name="tp-pop">
        <button v-if="bouge && !auto" type="button" class="tp-plan-zone" @click="rechercherIci">
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M11 18a7 7 0 100-14 7 7 0 000 14zM20 20l-3.5-3.5" /></svg>
          Rechercher dans cette zone
        </button>
        <span v-else-if="chargement" class="tp-plan-chargement"><AppChargement taille="petit" texte="Chargement" /></span>
      </Transition>
      <label class="tp-plan-auto">
        <input v-model="auto" type="checkbox" />
        Mettre à jour en déplaçant la carte
      </label>
    </template>
  </div>
</template>

<style scoped>
.plan {
  position: relative;
  overflow: hidden;
  isolation: isolate; /* les calques de Leaflet (z-index 400 à 1000) restent sous l'en-tête et les fenêtres */
  background: var(--surface2);
}
.zone {
  position: absolute;
  inset: 0;
}
</style>
