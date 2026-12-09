<script setup lang="ts">
// Une carte de chiffre clé du tableau de bord (lot 20.1) : petite icône, titre, grand chiffre, une ligne d'explication,
// et un clic qui ouvre la page qui le détaille. Ex. « Devis en attente » · « 3 » · « 560,00 € si tous sont acceptés ».
import AppIcone from '../ui/AppIcone.vue'
import type { NomIcone } from '../../outils/icones'

defineProps<{
  icone: NomIcone
  titre: string
  valeur: string
  detail: string
  vers: string
  teinte?: 'vert' | 'orange' | 'bleu' | 'violet' // fond de l'icône (teintes de la charte)
  puce?: { texte: string; etat: 'ok' | 'att' | 'err' | 'neutre' | 'accent' }
}>()
</script>

<template>
  <RouterLink :to="vers" class="tc">
    <span class="tc-haut">
      <span class="tc-ico" :class="`tc-${teinte ?? 'vert'}`"><AppIcone :nom="icone" class="size-5" /></span>
      <span class="tc-titre">{{ titre }}</span>
      <span v-if="puce" class="puce" :class="`p-${puce.etat}`">{{ puce.texte }}</span>
    </span>
    <b class="tc-valeur">{{ valeur }}</b>
    <span class="tc-detail">{{ detail }}</span>
  </RouterLink>
</template>

<style scoped>
.tc {
  display: flex; flex-direction: column; gap: 6px; min-width: 0; padding: 16px; text-decoration: none; color: inherit;
  background: var(--surface); border: 1px solid var(--bord); border-radius: 18px; transition: border-color 0.15s, transform 0.15s, box-shadow 0.15s;
}
.tc:hover, .tc:focus-visible { border-color: var(--primaire); transform: translateY(-2px); box-shadow: var(--ombre-carte); }
.tc-haut { display: flex; align-items: center; gap: 10px; min-width: 0; }
.tc-ico { width: 36px; height: 36px; border-radius: 12px; display: grid; place-items: center; flex: none; }
.tc-vert { background: var(--teinte-vert); color: var(--teinte-vert-texte); }
.tc-orange { background: var(--teinte-orange); color: var(--teinte-orange-texte); }
.tc-bleu { background: var(--teinte-bleu); color: var(--teinte-bleu-texte); }
.tc-violet { background: var(--teinte-violet); color: var(--teinte-violet-texte); }
.tc-titre { font-size: 14px; font-weight: 600; color: var(--texte-doux); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.tc-haut .puce { margin-left: auto; }
.tc-valeur { font-family: var(--police-titre); font-size: 28px; font-weight: 800; line-height: 1.15; color: var(--texte); font-variant-numeric: tabular-nums; overflow-wrap: anywhere; }
.tc-detail { font-size: 14px; color: var(--texte-doux); }
</style>
