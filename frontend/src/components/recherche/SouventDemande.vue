<script setup lang="ts">
// Lot 18.6 (.doc/ihm/RM-ACCUEIL-IHM.md) : les métiers les plus demandés autour de la ville, par simples calculs (sans IA).
// Client : « Souvent demandé près de chez vous », des boutons qui ouvrent « Trouver » sur ce métier.
// Prestataire (refait le 12/12/2026, Raphael : « en plus simple car on ne comprend pas bien ») : un classement de 3 lignes,
// sans ses propres rendez-vous. Ex. « 1 · Électricien [Votre métier] · 23 fois », « 2 · Promeneur de chiens · 15 fois ».
import { computed, ref, watch } from 'vue'
import { appelerServeur } from '../../api'

interface Tendance {
  metier_id: number
  nom: string
  nombre: number // demandes publiées + rendez-vous pris
}

const props = defineProps<{ ville: { id: number; nom: string } | null; mesMetiers?: number[]; prestataire?: boolean }>()
const tendances = ref<Tendance[]>([])

watch(
  () => props.ville?.id,
  async (id) => {
    tendances.value = []
    if (!id) return
    const r = await appelerServeur<{ tendances: Tendance[] }>(`/api/tendances?commune_id=${id}`).catch(() => null)
    tendances.value = r?.tendances ?? []
  },
  { immediate: true },
)

/** Les 3 premiers, plus mes métiers s'ils sont juste après (4e à 6e) */
const classement = computed(() =>
  tendances.value
    .map((t, i) => ({ ...t, rang: i + 1, aMoi: !!props.mesMetiers?.includes(t.metier_id) }))
    .filter((t) => t.rang <= 3 || t.aMoi),
)
</script>

<template>
  <section v-if="ville && tendances.length && prestataire" class="section">
    <h2>Les métiers les plus demandés</h2>
    <div class="carte flex flex-col gap-3 p-[18px]">
      <p class="doux">Par les clients autour de {{ ville.nom }}, ces 2 derniers mois.</p>
      <ol class="classement">
        <li v-for="t in classement" :key="t.metier_id" :class="{ mien: t.aMoi }">
          <span class="rang">{{ t.rang }}</span>
          <span class="nom"><b>{{ t.nom }}</b><span v-if="t.aMoi" class="puce p-ok">Votre métier</span></span>
          <span class="doux">{{ t.nombre }} fois</span>
        </li>
      </ol>
      <p class="doux petit">Vous en faites un autre ? <RouterLink class="lien" to="/profil?modifier=1">Ajouter un métier</RouterLink></p>
    </div>
  </section>

  <section v-else-if="ville && tendances.length" class="section">
    <h2>Souvent demandé près de chez vous</h2>
    <div class="carte chips p-[18px]">
      <RouterLink
        v-for="t in tendances"
        :key="t.metier_id"
        class="chip text-texte no-underline"
        :to="{ path: '/trouver', query: { ville: String(ville.id), metier: String(t.metier_id) } }"
      >
        {{ t.nom }}
      </RouterLink>
    </div>
  </section>
</template>

<style scoped>
.classement {
  display: flex;
  flex-direction: column;
  margin: 0;
  padding: 0;
  list-style: none;
}
.classement li {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 10px 0;
  border-top: 1px solid var(--bord);
}
.classement li > .doux {
  flex: none;
}
.rang {
  flex: none;
  display: grid;
  place-items: center;
  width: 30px;
  height: 30px;
  border-radius: 50%;
  background: var(--surface2);
  font-weight: 800;
}
.mien .rang {
  background: var(--primaire);
  color: var(--primaire-texte);
}
.nom {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 4px 8px;
}
</style>
