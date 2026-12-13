<script setup lang="ts">
// Un prestataire dans la liste de « Trouver » (refonte du 08/12/2026, inspirée de Getaround : une carte simple, le
// prix en bas à droite). Photo (ou initiales), nom, métier, « ★ 4,8 (23 avis) · Pessac · 1,2 km », pastilles
// (Professionnel / Particulier, Disponible aujourd'hui, Immédiat), prix de l'heure, et le cœur (= s'abonner).
// Survol ou focus clavier → « survol » (son étiquette s'allume sur le plan, le plan ne bouge pas) ;
// clic ou Entrée → « choisir » (la page ouvre sa fiche). Jamais la rue.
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
  /** Son étiquette est survolée sur le plan */
  allumee: boolean
  /** Prestataire choisi (clic sur son étiquette) */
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
    class="tp-carte"
    :class="{ allumee, choisie }"
    :style="{ '--rang': Math.min(rang, 12) }"
    tabindex="0"
    role="link"
    :aria-label="`${carte.nom_affiche}, ${metier.nom}, ${carte.ville}, ${kilometres(carte.distance_km)} : voir son profil`"
    :data-prestataire="carte.prestataire_id"
    @mouseenter="emit('survol', carte.prestataire_id)"
    @mouseleave="emit('survol', null)"
    @focus="emit('survol', carte.prestataire_id)"
    @blur="emit('survol', null)"
    @click="emit('choisir', carte.prestataire_id)"
    @keydown.enter.prevent="emit('choisir', carte.prestataire_id)"
  >
    <AvatarPrestataire :id="carte.prestataire_id" :nom="carte.nom_affiche" :a-une-photo="carte.a_une_photo" taille="petite" />

    <div class="tp-infos">
      <div class="tp-nom">
        <b>{{ carte.nom_affiche }}</b>
      </div>
        <button
          v-if="!aMoi"
          type="button"
          class="tp-coeur"
          :class="{ plein: carte.abonne, bat }"
          :aria-pressed="carte.abonne"
          :aria-label="carte.abonne ? `Ne plus suivre ${carte.nom_affiche}` : `Suivre ${carte.nom_affiche}`"
          :title="carte.abonne ? 'Vous le suivez (abonné)' : 'Le suivre (s’abonner)'"
          :disabled="occupe"
          @click.stop="coeur"
          @keydown.enter.stop
        >
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 20.5s-7.5-4.6-7.5-10.2A4.3 4.3 0 0112 7.6a4.3 4.3 0 017.5 2.7c0 5.6-7.5 10.2-7.5 10.2z" /></svg>
        </button>
      <span class="tp-metier">{{ metier.nom }}</span>
      <span class="tp-ligne">
        <template v-if="carte.nouveau"><span class="tp-nouveau">Nouveau</span></template>
        <template v-else><span class="etoile">★ {{ noteLisible(carte.note ?? 0) }}</span> ({{ carte.nombre_avis }} avis)</template>
        · {{ carte.ville }} · {{ kilometres(carte.distance_km) }}
      </span>
      <div class="tp-puces">
        <span v-if="carte.siret_verifie" class="puce p-ok"><AppIcone nom="bouclier" class="size-4" />Professionnel</span>
        <span v-else class="puce p-neutre">Particulier</span>
        <span v-if="carte.dispo_aujourdhui" class="puce tp-dispo"><i></i>Libre aujourd’hui</span>
        <PastilleReservation v-if="metier.reservable" :immediat="carte.reservation_immediate" />
        <span v-if="metier.reduction" class="puce p-ok" :title="metier.reduction"><AppIcone nom="pourcent" class="size-4" />{{ metier.reduction.split(' · ')[0] }}</span>
      </div>
    </div>

    <div class="tp-prix">
      <template v-if="prix && metier.prix_reduit_centimes && prix === metier.prix_centimes">
        <s class="doux">{{ euros(prix) }}</s><b>{{ euros(metier.prix_reduit_centimes) }}</b><span>/heure</span>
      </template>
      <template v-else-if="prix"><b>{{ euros(prix) }}</b><span>/heure</span></template>
      <span v-else class="sur-devis">Prix sur demande</span>
    </div>
  </article>
</template>
