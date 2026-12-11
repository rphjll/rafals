<script setup lang="ts">
// Le SEUL squelette de rafals (11/12/2026, choix de Raphael sur la maquette : « D ») : pendant qu'une liste ou une carte charge,
// on montre sa forme en gris avec un reflet qui passe ; quand elle arrive, la page ne saute pas.
// Les boutons et les petites zones, eux, utilisent AppChargement (les 3 points).
// Ex. « Trouver un prestataire » : <AppSquelette forme="carte" :nombre="6" :empile="false" class="tp-cartes" />.
// Ex. une liste de documents : <AppSquelette forme="ligne" :nombre="4" />.
withDefaults(
  defineProps<{
    // carte : rond + 2 lignes + pastille (une personne) ; ligne : rond + 2 lignes sur une seule bande ; bloc : un pavé plein
    forme?: 'carte' | 'ligne' | 'bloc'
    nombre?: number
    // Hauteur d'un bloc (ex. « 120px »)
    hauteur?: string
    etiquette?: string
    // false : l'écran range lui-même les formes (ex. la grille « tp-cartes » de Trouver) ; sinon l'une sous l'autre
    empile?: boolean
  }>(),
  { forme: 'ligne', nombre: 3, hauteur: '96px', etiquette: 'Chargement', empile: true },
)
</script>

<template>
  <div :class="{ empile }" aria-busy="true" role="status" :aria-label="etiquette">
    <div v-for="n in nombre" :key="n" class="sq" :class="`f-${forme}`" :style="forme === 'bloc' ? { height: hauteur } : undefined" aria-hidden="true">
      <template v-if="forme !== 'bloc'"><i class="rond"></i><i class="l1"></i><i class="l2"></i><i v-if="forme === 'carte'" class="l3"></i></template>
    </div>
  </div>
</template>

<style scoped>
.empile { display: flex; flex-direction: column; gap: 10px; }
.sq { position: relative; overflow: hidden; border: 1px solid var(--bord); border-radius: 18px; background: var(--surface); }
.sq i { display: block; border-radius: 8px; background: var(--surface2); }
.sq::after { content: ''; position: absolute; inset: 0; transform: translateX(-100%); background: linear-gradient(90deg, transparent, color-mix(in srgb, var(--texte) 7%, transparent), transparent); animation: sq-brille 1.3s infinite; }
.f-carte { display: grid; grid-template-columns: 56px 1fr; grid-template-rows: auto auto auto; gap: 10px 12px; padding: 16px; }
.f-carte .rond { grid-row: span 2; width: 56px; height: 56px; border-radius: 50%; }
.f-carte .l1 { height: 16px; width: 55%; }
.f-carte .l2 { height: 12px; width: 75%; }
.f-carte .l3 { grid-column: 1 / -1; height: 24px; width: 45%; border-radius: 999px; }
.f-ligne { display: grid; grid-template-columns: 40px 1fr; gap: 8px 12px; padding: 12px 14px; border-radius: 14px; }
.f-ligne .rond { grid-row: span 2; width: 40px; height: 40px; border-radius: 50%; }
.f-ligne .l1 { height: 13px; width: 50%; align-self: end; }
.f-ligne .l2 { height: 11px; width: 70%; }
.f-bloc { background: var(--surface2); }
@keyframes sq-brille { to { transform: translateX(100%); } }
@media (prefers-reduced-motion: reduce) { .sq::after { animation: none; } }
</style>
