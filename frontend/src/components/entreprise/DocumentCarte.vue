<script setup lang="ts">
// Une carte de la bibliothèque « Documents » (lot 20.4) : vignette (aperçu de la photo, ou dessin coloré selon le format),
// nom, « PDF · 240 Ko · 08/12/2026 », puis le dossier et les liens (client, prospect, tâche).
// Clic sur la carte = ouvrir (un PDF ou une photo s'ouvre dans un nouvel onglet, un devis sur sa page).
// Boutons : [Télécharger] pour un fichier ; [Ranger] et [Supprimer] pour un fichier déposé par le prestataire.
import { computed, ref } from 'vue'
import { useRouter } from 'vue-router'
import { formaterDate } from '../../outils/dates'
import { detail, estImage, icone, teinte, type DocumentVisible } from '../../outils/entreprise_documents'
import AppBouton from '../ui/AppBouton.vue'
import AppIcone from '../ui/AppIcone.vue'

const props = defineProps<{ document: DocumentVisible }>()
const emit = defineEmits<{ ranger: []; supprimer: [] }>()
const routeur = useRouter()
const apercuRate = ref(false)

const depose = computed(() => props.document.sorte === 'depose')
const avecApercu = computed(() => estImage(props.document) && !apercuRate.value)
const liens = computed(() =>
  [
    props.document.client_nom && { texte: props.document.client_nom, titre: 'Client' },
    props.document.prospect_nom && { texte: props.document.prospect_nom, titre: 'Prospect' },
    props.document.tache_nom && { texte: props.document.tache_nom, titre: 'Tâche' },
  ].filter((l): l is { texte: string; titre: string } => !!l),
)

function ouvrir() {
  if (props.document.sorte === 'devis') routeur.push(props.document.lien)
  else window.open(props.document.lien, '_blank', 'noopener')
}

function telecharger() {
  // Un document déposé s'enregistre sous son nom ; une facture s'ouvre (on l'enregistre depuis le lecteur PDF)
  if (depose.value) window.location.href = `${props.document.lien}?telecharger=true`
  else window.open(props.document.lien, '_blank', 'noopener')
}
</script>

<template>
  <article class="doc-carte">
    <button type="button" class="doc-ouvrir" :aria-label="`Ouvrir ${document.nom}`" @click="ouvrir">
      <div class="doc-vignette" :class="avecApercu ? 'bg-surface2' : teinte(document)">
        <img v-if="avecApercu" :src="document.lien" alt="" loading="lazy" @error="apercuRate = true" />
        <template v-else>
          <AppIcone :nom="icone(document)" class="size-9" />
          <span class="doc-format">{{ document.format }}</span>
        </template>
      </div>
      <div class="doc-texte">
        <b :title="document.nom">{{ document.nom }}</b>
        <span>{{ detail(document, formaterDate(document.cree_le)) }}</span>
      </div>
    </button>
    <div v-if="document.dossier || liens.length" class="doc-etiquettes">
      <span v-if="document.dossier" class="puce p-neutre">{{ document.dossier }}</span>
      <span v-for="lien in liens" :key="lien.titre" class="puce p-accent" :title="lien.titre">{{ lien.texte }}</span>
    </div>
    <div class="doc-actions">
      <AppBouton v-if="document.sorte === 'devis'" variante="secondaire" petit @click="ouvrir">Voir le devis</AppBouton>
      <AppBouton v-else variante="secondaire" petit @click="telecharger">
        <AppIcone nom="telecharger" class="size-4" /> Télécharger
      </AppBouton>
      <template v-if="depose">
        <AppBouton variante="secondaire" petit @click="emit('ranger')">Ranger</AppBouton>
        <AppBouton variante="danger" petit class="doc-supprimer" @click="emit('supprimer')">
          Supprimer
        </AppBouton>
      </template>
    </div>
  </article>
</template>

<style scoped>
.doc-carte {
  display: flex;
  flex-direction: column;
  gap: 10px;
  padding: 10px 10px 12px;
  background: var(--surface);
  border: 1px solid var(--bord);
  border-radius: 18px;
  transition: border-color 0.15s, transform 0.15s, box-shadow 0.15s;
  min-width: 0;
}
.doc-carte:hover {
  border-color: var(--primaire);
  transform: translateY(-2px);
  box-shadow: var(--ombre-carte);
}
.doc-ouvrir {
  display: flex;
  flex-direction: column;
  gap: 10px;
  text-align: left;
  background: none;
  border: 0;
  padding: 0;
  cursor: pointer;
  color: inherit;
  min-width: 0;
}
.doc-vignette {
  position: relative;
  aspect-ratio: 4 / 3;
  border-radius: 12px;
  display: grid;
  place-items: center;
  overflow: hidden;
}
.doc-vignette img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}
.doc-format {
  position: absolute;
  bottom: 8px;
  right: 8px;
  padding: 2px 8px;
  border-radius: 999px;
  background: var(--surface);
  color: var(--texte);
  font-size: 12px;
  font-weight: 800;
  letter-spacing: 0.02em;
}
.doc-texte {
  display: flex;
  flex-direction: column;
  gap: 2px;
  padding: 0 4px;
  min-width: 0;
}
.doc-texte b {
  font-weight: 700;
  line-height: 1.3;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  overflow-wrap: anywhere;
}
.doc-texte span {
  color: var(--texte-doux);
  font-size: 13px;
}
.doc-etiquettes {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  padding: 0 4px;
}
.doc-etiquettes .puce {
  max-width: 100%;
  overflow: hidden;
  text-overflow: ellipsis;
}
.doc-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-top: auto;
  padding: 0 4px;
}
.doc-supprimer {
  margin-left: auto;
}
</style>
