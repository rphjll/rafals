<script setup lang="ts">
// Le SEUL signe « ça charge » de rafals pour une petite zone (11/12/2026, choix de Raphael sur la maquette :
// « B avec les points mais qui sautent un peu l'un après l'autre ») : 3 points vert, orange, vert qui sautent à tour de rôle.
// Les listes et les cartes, elles, utilisent AppSquelette (la forme grise de ce qui va s'afficher).
// Ex. bouton [Enregistrer] occupé : 3 points blancs de 6 px à la place du mot (AppBouton s'en charge seul).
// Ex. « Créneaux libres » en recherche : <AppChargement texte="Recherche des créneaux libres" />.
withDefaults(
  defineProps<{
    // petit : dans un bouton ou une ligne (points de 6 px) ; moyen : une carte ; grand : une page entière
    taille?: 'petit' | 'moyen' | 'grand'
    // Phrase courte sous les points (moyen et grand) ou à côté (petit)
    texte?: string
    // Points de la couleur du texte autour (ex. blancs dans un bouton vert) au lieu du vert et orange
    couleurTexte?: boolean
  }>(),
  { taille: 'moyen', texte: '', couleurTexte: false },
)
</script>

<template>
  <span class="charge" :class="[taille, { 'couleur-texte': couleurTexte }]" role="status" :aria-label="texte || 'Chargement'">
    <span class="points" aria-hidden="true"><i></i><i></i><i></i></span>
    <span v-if="texte" class="texte" aria-hidden="true">{{ texte }}…</span>
  </span>
</template>

<style scoped>
.charge { display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 10px; color: var(--texte-doux); font-size: 14px; }
.charge.moyen { padding: 24px 12px; }
.charge.grand { min-height: 40vh; padding: 32px 12px; font-size: 15px; gap: 14px; }
.charge.petit { display: inline-flex; flex-direction: row; gap: 8px; font-size: 14px; }
.points { display: inline-flex; align-items: center; gap: var(--ecart); --point: 8px; --ecart: 5px; --saut: -6px; height: calc(var(--point) - var(--saut)); padding-top: calc(0px - var(--saut)); box-sizing: border-box; }
.petit .points { --point: 6px; --ecart: 4px; --saut: -4px; }
.grand .points { --point: 11px; --ecart: 7px; --saut: -9px; }
.points i { display: block; width: var(--point); height: var(--point); border-radius: 50%; background: var(--primaire); animation: charge-saute 1.1s ease-in-out infinite; }
.points i:nth-child(2) { background: var(--accent); animation-delay: 0.14s; }
.points i:nth-child(3) { animation-delay: 0.28s; }
.couleur-texte .points i { background: currentColor; }
@keyframes charge-saute {
  0%, 60%, 100% { transform: translateY(0); }
  30% { transform: translateY(var(--saut)); }
}
@media (prefers-reduced-motion: reduce) {
  .points i { animation-name: charge-respire; }
  @keyframes charge-respire { 0%, 60%, 100% { opacity: 0.35; } 30% { opacity: 1; } }
}
</style>
