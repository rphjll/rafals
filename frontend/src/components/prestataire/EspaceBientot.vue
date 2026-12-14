<script setup lang="ts">
// Page réservée au prémium, tant que le prémium est fermé (PREMIUM_OUVERT=false, RM-PAIEMENTS N19) : on n'y arrive que
// par son adresse ou un ancien lien. Ex. « Mes clients — Cet espace ouvre bientôt. » [Revenir à Mon activité]
import { useRouter } from 'vue-router'
import AppBouton from '../ui/AppBouton.vue'
import AppCarte from '../ui/AppCarte.vue'

defineProps<{ titre: string }>()
const routeur = useRouter()
</script>

<template>
  <AppCarte :titre="titre" intro="Cet espace ouvre bientôt.">
    <AppBouton pleine-largeur @click="routeur.push('/mon-activite')">Revenir à Mon activité</AppBouton>
  </AppCarte>
</template>
