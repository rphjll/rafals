<script setup lang="ts">
// « Mon entreprise › Concurrents » (lot 20.5) : pour chacun de ses métiers, les autres prestataires rafals de la zone
// (prix, note, réservation immédiate), calculés à la demande. Seulement ce qu'un visiteur voit déjà dans « Trouver ».
// Rayon : 10, 20 (au départ) ou 50 km autour de sa ville. Règles : .doc/regles-metier/RM-ENTREPRISE-CONCURRENTS.md
import AppChargement from '../ui/AppChargement.vue'
import { ref, watch } from 'vue'
import { appelerServeur, messageErreur } from '../../api'
import type { ComparaisonVisible } from '../../outils/entreprise_concurrents'
import { note } from '../../outils/entreprise_concurrents'
import AppAlerte from '../ui/AppAlerte.vue'
import AppSegment from '../ui/AppSegment.vue'
import ConcurrentMetier from './ConcurrentMetier.vue'

const rayon = ref(20)
const rayons = [10, 20, 50].map((km) => ({ valeur: km, texte: `${km} km` }))
const donnees = ref<ComparaisonVisible | null>(null)
const erreur = ref('')
const chargement = ref(true)

async function charger() {
  chargement.value = true
  erreur.value = ''
  try {
    donnees.value = await appelerServeur<ComparaisonVisible>(`/api/moi/entreprise/concurrents?rayon_km=${rayon.value}`)
  } catch (e) {
    erreur.value = messageErreur(e)
  } finally {
    chargement.value = false
  }
}
watch(rayon, charger, { immediate: true })
</script>

<template>
  <div class="section concurrents">
    <div class="haut">
      <div>
        <h2 class="titre">Vos concurrents sur rafals</h2>
        <p class="doux">
          Les autres prestataires de vos métiers autour
          <template v-if="donnees">de {{ donnees.ville }}</template><template v-else>de chez vous</template>,
          avec les prix et les notes que tout le monde voit déjà.
        </p>
      </div>
      <AppSegment v-model="rayon" etiquette="Distance autour de votre ville" :options="rayons" en-ligne />
    </div>

    <AppAlerte v-if="erreur">{{ erreur }}</AppAlerte>

    <template v-else-if="donnees">
      <AppAlerte v-if="!donnees.ma_page_visible" etat="attente">
        Votre page est cachée en ce moment (activité en pause ou bloquée) : les clients ne vous voient pas à côté d'eux.
      </AppAlerte>
      <p class="ma-note doux">
        Votre note :
        <b>{{ donnees.ma_note !== null ? `${note(donnees.ma_note)} ★ · ${donnees.mon_nombre_avis} avis` : 'aucun avis pour l’instant' }}</b>
      </p>
      <div class="liste-metiers" :class="{ attente: chargement }">
        <ConcurrentMetier
          v-for="m in donnees.metiers"
          :key="m.metier_id"
          :comparatif="m"
          :rayon="donnees.rayon_km"
          :ville="donnees.ville"
          :seuil="donnees.seuil"
        />
      </div>
      <p class="doux petit">
        Calculé à l'instant avec les prestataires visibles sur rafals, depuis {{ donnees.ville }}. Sous {{ donnees.seuil }} prix
        (ou {{ donnees.seuil }} notes), aucun chiffre n'est montré, pour ne jamais dévoiler une seule personne.
      </p>
    </template>

    <div v-else-if="chargement" class="carte"><AppChargement texte="Calcul en cours" /></div>
  </div>
</template>

<style scoped>
.concurrents { gap: 16px; }
.haut { display: flex; flex-wrap: wrap; align-items: flex-end; justify-content: space-between; gap: 12px; }
.titre { font-family: var(--police-titre); font-size: 22px; font-weight: 800; }
.doux { color: var(--texte-doux); }
.petit { font-size: 13.5px; }
.ma-note b { color: var(--texte); }
.liste-metiers { display: flex; flex-direction: column; gap: 16px; transition: opacity 0.15s; }
.liste-metiers.attente { opacity: 0.55; }
</style>
