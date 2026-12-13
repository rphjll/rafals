<script setup lang="ts">
// Fenêtre propre à rafals : jamais la fenêtre grise du navigateur (CONVENTIONS-IHM).
// Échap, la croix en haut à droite ou un clic sur le fond la ferme ; le pied (boutons) ne change pas de hauteur ; un contenu trop haut défile.
import { nextTick, onBeforeUnmount, ref, watch } from 'vue'
import AppIcone from './AppIcone.vue'

// « large » : pour un contenu à plusieurs colonnes (ex. la semaine type, les réglages de l'agenda)
const props = defineProps<{ ouverte: boolean; titre: string; large?: boolean }>()
const emit = defineEmits<{ fermer: [] }>()
const cadre = ref<HTMLElement | null>(null)

function surTouche(evenement: KeyboardEvent) {
  if (evenement.key === 'Escape') emit('fermer')
}

watch(
  () => props.ouverte,
  async (ouverte) => {
    if (ouverte) {
      document.addEventListener('keydown', surTouche)
      await nextTick()
      cadre.value?.querySelector<HTMLElement>('input, select, textarea, button:not(.fenetre-croix)')?.focus()
    } else {
      document.removeEventListener('keydown', surTouche)
    }
  },
)
onBeforeUnmount(() => document.removeEventListener('keydown', surTouche))
</script>

<template>
  <Teleport to="body">
    <div
      v-if="ouverte"
      class="voile"
      @click.self="emit('fermer')"
    >
      <div
        ref="cadre"
        role="dialog"
        aria-modal="true"
        :aria-label="titre"
        class="fenetre text-texte"
      >
        <div class="fenetre-tete">
          <h2>{{ titre }}</h2>
          <button type="button" class="fenetre-croix" aria-label="Fermer" @click="emit('fermer')"><AppIcone nom="croix" /></button>
        </div>
        <div class="flex min-w-0 flex-col gap-3 leading-relaxed"><slot /></div>
        <div v-if="$slots.pied" class="btns f-btns">
          <slot name="pied" />
        </div>
      </div>
    </div>
  </Teleport>
</template>
