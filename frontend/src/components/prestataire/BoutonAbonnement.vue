<script setup lang="ts">
// [S'abonner] / [Abonné ✓] (.doc/regles-metier/RM-ABONNEMENTS.md) : le même bouton sur les cartes de « Trouver un
// prestataire » (petit) et sur la page publique. Pas connecté : connexion, puis retour ici. Un 2e clic se désabonne.
// Absent sur son propre profil (c'est à la page qui l'affiche de ne pas le montrer).
import { useAbonnement } from '../../composables/useAbonnement'
import type { EtatAbonnement } from '../../outils/abonnements'
import AppIcone from '../ui/AppIcone.vue'

const props = withDefaults(defineProps<{ prestataireId: number; nom: string; abonne: boolean; petit?: boolean }>(), { petit: false })
const emit = defineEmits<{ change: [etat: EtatAbonnement] }>()
const { basculer: changer, occupe } = useAbonnement()

async function basculer() {
  const etat = await changer(props.prestataireId, props.nom, props.abonne)
  if (etat) emit('change', etat)
}
</script>

<template>
  <!-- Comme la grande maquette : [♡ S'abonner] blanc bordé, [✓ Abonné] vert pâle -->
  <button
    type="button"
    class="btn relative z-10"
    :class="[abonne ? 'btn-ok' : 'btn-2', petit ? 'btn-petit' : '', occupe ? 'cursor-wait opacity-70' : 'cursor-pointer!']"
    :aria-pressed="abonne"
    :disabled="occupe"
    @click.stop.prevent="basculer"
  >
    <AppIcone :nom="abonne ? 'ok' : 'coeur'" />{{ abonne ? 'Abonné' : 'S’abonner' }}
  </button>
</template>
