<script setup lang="ts">
// Une tâche dans la liste « À faire » : la case ronde (cocher en un geste), le titre, le jour, la pastille « Urgent »
// et le client / prospect / devis lié. Un clic ailleurs sur la ligne ouvre le détail (TacheFenetre).
import { computed } from 'vue'
import { TEXTES_LIEN, texteEcheance, type Tache } from '../../outils/entreprise_taches'
import AppIcone from '../ui/AppIcone.vue'

const props = defineProps<{ tache: Tache; cochee: boolean }>()
const emit = defineEmits<{ cocher: []; ouvrir: [] }>()

const enRetard = computed(() => props.tache.groupe === 'en_retard' && !props.cochee)
</script>

<template>
  <div
    class="tache"
    :class="{ cochee, urgente: tache.priorite === 'urgente' && !cochee, retard: enRetard }"
  >
    <button
      type="button"
      class="rond"
      :aria-pressed="cochee"
      :aria-label="cochee ? `Remettre « ${tache.titre} » à faire` : `Cocher « ${tache.titre} » : c'est fait`"
      @click="emit('cocher')"
    >
      <AppIcone nom="ok" class="coche" />
    </button>
    <button type="button" class="corps" @click="emit('ouvrir')">
      <span class="titre">{{ tache.titre }}</span>
      <span class="infos">
        <span class="jour" :class="{ 'text-erreur': enRetard }">{{ texteEcheance(tache) }}</span>
        <span v-if="tache.priorite === 'urgente' && !cochee" class="puce p-err">Urgent</span>
        <span v-if="tache.lien_texte" class="lien" :title="`${TEXTES_LIEN[tache.lien_sorte!]} : ${tache.lien_texte}`">
          <AppIcone :nom="tache.lien_sorte === 'devis' ? 'devis' : 'clients'" class="size-[15px]" />
          {{ tache.lien_texte }}
        </span>
        <span v-if="tache.detail" class="note" aria-label="Avec un détail">···</span>
      </span>
    </button>
  </div>
</template>

<style scoped>
.tache {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 6px 10px 6px 6px;
  background: var(--surface);
  border: 1px solid var(--bord);
  border-radius: 16px;
  transition: border-color 0.15s, box-shadow 0.15s, opacity 0.35s;
  min-width: 0;
}
.tache:hover { border-color: var(--primaire); box-shadow: var(--ombre-carte); }
/* Pastille de priorité : un trait de couleur à gauche */
.tache.urgente { border-left: 4px solid var(--erreur); }
.tache.retard:not(.urgente) { border-left: 4px solid var(--attente); }

.rond {
  flex: none;
  width: 44px;
  height: 44px;
  display: grid;
  place-items: center;
  border: none;
  background: none;
  cursor: pointer;
  border-radius: 50%;
}
.rond::before {
  content: '';
  grid-area: 1 / 1;
  width: 24px;
  height: 24px;
  border-radius: 50%;
  border: 2px solid var(--bord);
  background: var(--surface);
  transition: background 0.25s, border-color 0.25s, transform 0.25s;
}
.tache.urgente .rond::before { border-color: var(--erreur); }
.rond:hover::before { border-color: var(--primaire); background: var(--primaire-doux); }
.coche {
  grid-area: 1 / 1;
  width: 15px;
  height: 15px;
  color: var(--primaire-texte);
  stroke-width: 3;
  opacity: 0;
  transform: scale(0.4);
  transition: opacity 0.2s, transform 0.25s cubic-bezier(0.3, 1.6, 0.5, 1);
  position: relative;
}
.rond:hover .coche { opacity: 0.35; transform: scale(1); color: var(--primaire); }
.tache.cochee .rond::before { background: var(--ok); border-color: var(--ok); animation: rebond 0.35s ease; }
.tache.cochee .coche { opacity: 1; transform: scale(1); color: var(--primaire-texte); }

.corps {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 3px;
  text-align: left;
  background: none;
  border: none;
  padding: 8px 4px;
  cursor: pointer;
  color: inherit;
  min-height: 42px;
}
.titre {
  font-weight: 700;
  overflow-wrap: anywhere;
  background: linear-gradient(currentColor, currentColor) no-repeat 0 55% / 0 1.5px;
  transition: background-size 0.35s ease, color 0.35s;
  width: fit-content;
}
.tache.cochee .titre { background-size: 100% 1.5px; color: var(--texte-doux); }
.infos { display: flex; flex-wrap: wrap; align-items: center; gap: 6px 10px; font-size: 14px; color: var(--texte-doux); }
.lien {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  max-width: 100%;
  padding: 2px 9px;
  border-radius: 999px;
  background: var(--surface2);
  border: 1px solid var(--bord);
  font-weight: 600;
  font-size: 13px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.note { font-weight: 800; letter-spacing: 1px; }

@keyframes rebond {
  0% { transform: scale(1); }
  45% { transform: scale(1.25); }
  100% { transform: scale(1); }
}
@media (prefers-reduced-motion: reduce) {
  .tache, .rond::before, .coche, .titre { transition: none; animation: none; }
}
</style>
