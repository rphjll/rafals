<script setup lang="ts">
// Un prestataire dans la liste de « Trouver » (cahier des charges de Raphael du 26/11/2026, § 3) : photo ronde (ou
// initiales), nom, « Électricien · Pessac, 1,2 km », note ou « Nouveau sur rafals », Professionnel / Particulier,
// « à partir de 25 €/h », abonnés, « Disponible aujourd'hui », et le cœur (= s'abonner, RM-ABONNEMENTS).
// Survol ou focus clavier → « survol » (l'épingle s'allume) ; clic ou Entrée → « choisir » (la page décide : sur
// ordinateur la carte vole jusqu'à lui, sur téléphone sa fiche s'ouvre). Jamais la rue.
import { ref, watch } from 'vue'
import { useAbonnement } from '../../composables/useAbonnement'
import { euros } from '../../outils/prix'
import { noteLisible } from '../../outils/recherche'
import { type CarteAutour, type MetierDeLaCarte, kilometres } from '../../outils/trouver'
import AvatarPrestataire from '../prestataire/AvatarPrestataire.vue'
import PastilleReservation from '../prestataire/PastilleReservation.vue'
import AppIcone from '../ui/AppIcone.vue'

const props = defineProps<{
  carte: CarteAutour
  metier: MetierDeLaCarte
  prix: number | null
  /** L'épingle de ce prestataire est survolée sur le plan */
  allumee: boolean
  /** Prestataire choisi (clic sur la carte ou sur son épingle) */
  choisie: boolean
  /** Sa place dans la liste : les cartes apparaissent l'une après l'autre */
  rang: number
  /** Son propre profil : pas de cœur */
  aMoi: boolean
}>()
const emit = defineEmits<{ survol: [id: number | null]; choisir: [id: number]; abonnement: [abonne: boolean, abonnes: number] }>()
const { basculer, occupe } = useAbonnement()
const bat = ref(false) // petite animation du cœur

async function coeur() {
  const etat = await basculer(props.carte.prestataire_id, props.carte.nom_affiche, props.carte.abonne)
  if (!etat) return
  emit('abonnement', etat.abonne, etat.abonnes)
  if (etat.abonne) {
    bat.value = false
    requestAnimationFrame(() => (bat.value = true))
  }
}
watch(() => props.carte.abonne, (a) => !a && (bat.value = false))
</script>

<template>
  <article
    class="presta tp-carte"
    :class="{ allumee, choisie }"
    :style="{ '--rang': Math.min(rang, 12) }"
    tabindex="0"
    :aria-label="`${carte.nom_affiche}, ${metier.nom}, ${carte.ville}, ${kilometres(carte.distance_km)}`"
    :data-prestataire="carte.prestataire_id"
    @mouseenter="emit('survol', carte.prestataire_id)"
    @mouseleave="emit('survol', null)"
    @focus="emit('survol', carte.prestataire_id)"
    @blur="emit('survol', null)"
    @click="emit('choisir', carte.prestataire_id)"
    @keydown.enter.prevent="emit('choisir', carte.prestataire_id)"
  >
    <div class="haut">
      <AvatarPrestataire :id="carte.prestataire_id" :nom="carte.nom_affiche" :a-une-photo="carte.a_une_photo" taille="petite" />
      <div class="min-w-0 flex-1">
        <b class="truncate">{{ carte.nom_affiche }}</b>
        <span class="doux petit">{{ metier.nom }} · {{ carte.ville }}, {{ kilometres(carte.distance_km) }}</span>
      </div>
      <button
        v-if="!aMoi"
        type="button"
        class="tp-coeur"
        :class="{ plein: carte.abonne, bat }"
        :aria-pressed="carte.abonne"
        :aria-label="carte.abonne ? `Ne plus suivre ${carte.nom_affiche}` : `Suivre ${carte.nom_affiche}`"
        :title="carte.abonne ? 'Dans mes favoris (abonné)' : 'Ajouter à mes favoris (s’abonner)'"
        :disabled="occupe"
        @click.stop="coeur"
        @keydown.enter.stop
      >
        <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 20.5s-7.5-4.6-7.5-10.2A4.3 4.3 0 0112 7.6a4.3 4.3 0 017.5 2.7c0 5.6-7.5 10.2-7.5 10.2z" /></svg>
      </button>
    </div>
    <div class="bas">
      <span v-if="carte.nouveau" class="puce p-att">Nouveau sur rafals</span>
      <span v-else class="etoile">★ {{ noteLisible(carte.note ?? 0) }} <span class="doux petit">({{ carte.nombre_avis }} avis)</span></span>
      <span v-if="carte.dispo_aujourdhui" class="puce tp-dispo"><i></i>Disponible aujourd’hui</span>
      <PastilleReservation v-if="metier.reservable" :immediat="carte.reservation_immediate" />
    </div>
    <div class="bas">
      <span v-if="carte.siret_verifie" class="puce p-ok"><AppIcone nom="bouclier" class="size-4" />Professionnel</span>
      <span v-else class="puce p-neutre">Particulier, non professionnel</span>
      <span class="tp-droite">
        <span v-if="prix" class="prix">à partir de {{ euros(prix) }}/h</span>
        <span v-if="carte.abonnes" class="doux petit">{{ carte.abonnes }} abonné{{ carte.abonnes > 1 ? 's' : '' }}</span>
      </span>
    </div>
  </article>
</template>
