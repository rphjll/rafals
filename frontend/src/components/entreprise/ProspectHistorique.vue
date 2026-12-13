<script setup lang="ts">
// Le détail d'une ligne ouverte de Mon entreprise › Clients (lot 20.2) : les boutons pour joindre la personne, puis
// l'historique des échanges (notes datées, la plus récente en haut), qu'on complète, corrige ou efface sur place.
// Ex. « 10/12/2026 · Rappelée, veut un devis salle de bain ».
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { appelerServeur, messageErreur } from '../../api'
import { useEcrireAuClient } from '../../composables/useEcrireAuClient'
import { useMessage } from '../../composables/useMessage'
import { formaterDate, formaterDateHeure } from '../../outils/dates'
import { ADRESSE_NOTES, type NoteEchange, type Personne, cibleNote, parametresNotes } from '../../outils/entreprise_prospects'
import { montant } from '../../outils/paiements'
import { formaterTelephone } from '../../outils/telephone'
import AppAlerte from '../ui/AppAlerte.vue'
import AppBouton from '../ui/AppBouton.vue'
import AppIcone from '../ui/AppIcone.vue'

const NOTE_MAX = 1000

const props = defineProps<{ personne: Personne }>()
// « change » : une note ajoutée ou effacée, la liste se relit (nombre de notes, dernière note, ordre)
const emit = defineEmits<{ modifier: []; supprimer: []; change: [] }>()
const routeur = useRouter()
const { afficherMessage } = useMessage()
const { enCours, erreurEcrire, ecrire } = useEcrireAuClient()

const notes = ref<NoteEchange[] | null>(null)
const erreur = ref('')
const texte = ref('')
const envoi = ref(false)
// La note en cours de correction (une seule à la fois) et son texte
const enCorrection = ref<number | null>(null)
const texteCorrige = ref('')

async function lire() {
  try {
    notes.value = await appelerServeur<NoteEchange[]>(`${ADRESSE_NOTES}?${parametresNotes(props.personne)}`)
  } catch (e) {
    erreur.value = messageErreur(e)
  }
}
onMounted(lire)

async function ajouter() {
  erreur.value = ''
  envoi.value = true
  try {
    const note = await appelerServeur<NoteEchange>(ADRESSE_NOTES, { ...cibleNote(props.personne), texte: texte.value })
    notes.value = [note, ...(notes.value ?? [])]
    texte.value = ''
    afficherMessage('Note ajoutée')
    emit('change')
  } catch (e) {
    erreur.value = messageErreur(e)
  } finally {
    envoi.value = false
  }
}

function corriger(note: NoteEchange) {
  enCorrection.value = note.id
  texteCorrige.value = note.texte
}

async function enregistrerCorrection(note: NoteEchange) {
  erreur.value = ''
  try {
    const corrigee = await appelerServeur<NoteEchange>(`${ADRESSE_NOTES}/${note.id}`, { texte: texteCorrige.value })
    notes.value = (notes.value ?? []).map((n) => (n.id === note.id ? corrigee : n))
    enCorrection.value = null
    emit('change')
  } catch (e) {
    erreur.value = messageErreur(e)
  }
}

async function effacer(note: NoteEchange) {
  erreur.value = ''
  try {
    await appelerServeur(`${ADRESSE_NOTES}/${note.id}/supprimer`, {})
    notes.value = (notes.value ?? []).filter((n) => n.id !== note.id)
    afficherMessage('Note effacée')
    emit('change')
  } catch (e) {
    erreur.value = messageErreur(e)
  }
}
</script>

<template>
  <div class="histo">
    <!-- Coordonnées et actions : on joint la personne en un clic -->
    <div class="btns">
      <a v-if="personne.telephone" class="btn btn-2 btn-petit" :href="`tel:${personne.telephone.replace(/[^\d+]/g, '')}`"><AppIcone nom="telephone" />{{ formaterTelephone(personne.telephone) }}</a>
      <a v-if="personne.email" class="btn btn-2 btn-petit" :href="`mailto:${personne.email}`"><AppIcone nom="mail" /><span style="overflow-wrap: anywhere">{{ personne.email }}</span></a>
      <AppBouton v-if="personne.client_id !== null && personne.peut_ecrire" petit :occupe="enCours === personne.client_id" @click="ecrire(personne.client_id!)"><AppIcone nom="messages" />Écrire sur rafals</AppBouton>
      <AppBouton v-if="personne.client_id !== null" variante="secondaire" petit @click="routeur.push(`/clients/${personne.client_id}`)">Voir sa fiche client</AppBouton>
    </div>
    <AppAlerte v-if="erreurEcrire?.clientId === personne.client_id">{{ erreurEcrire.texte }}</AppAlerte>
    <p v-if="personne.client_id !== null && (personne.paye_centimes || personne.prochain_rendez_vous)" class="doux petit">
      <template v-if="personne.paye_centimes">{{ montant(personne.paye_centimes) }} payés sur rafals</template>
      <template v-if="personne.paye_centimes && personne.prochain_rendez_vous"> · </template>
      <template v-if="personne.prochain_rendez_vous">prochain rendez-vous le {{ formaterDate(personne.prochain_rendez_vous) }}</template>
    </p>

    <!-- Nouvelle note -->
    <form class="nouvelle" @submit.prevent="ajouter">
      <label class="font-bold" :for="`note-${personne.cle}`">Noter un échange</label>
      <textarea :id="`note-${personne.cle}`" v-model="texte" rows="2" :maxlength="NOTE_MAX" placeholder="ex. Rappelée, veut un devis pour la salle de bain" />
      <div class="btns">
        <AppBouton type="submit" petit :occupe="envoi" :variante="texte.trim() ? 'principal' : 'secondaire'"><AppIcone nom="plus" />Ajouter la note du {{ formaterDate(new Date().toISOString()) }}</AppBouton>
      </div>
    </form>
    <AppAlerte v-if="erreur">{{ erreur }}</AppAlerte>

    <!-- Historique : une frise verticale, la plus récente en haut -->
    <p v-if="notes === null && !erreur" class="doux">Lecture…</p>
    <p v-else-if="notes && !notes.length" class="doux petit">Aucun échange noté pour l'instant.</p>
    <ol v-else-if="notes" class="frise">
      <li v-for="note in notes" :key="note.id">
        <span class="point" aria-hidden="true" />
        <div class="contenu">
          <small class="doux" :title="formaterDateHeure(note.cree_le)">{{ formaterDate(note.cree_le) }}</small>
          <template v-if="enCorrection === note.id">
            <textarea v-model="texteCorrige" rows="2" :maxlength="NOTE_MAX" :aria-label="`Corriger la note du ${formaterDate(note.cree_le)}`" />
            <div class="btns">
              <AppBouton petit @click="enregistrerCorrection(note)">Enregistrer</AppBouton>
              <AppBouton petit variante="secondaire" @click="enCorrection = null">Annuler</AppBouton>
            </div>
          </template>
          <template v-else>
            <p class="texte">{{ note.texte }}</p>
            <div class="mini">
              <button type="button" @click="corriger(note)">Corriger</button>
              <button type="button" class="rouge" @click="effacer(note)">Effacer</button>
            </div>
          </template>
        </div>
      </li>
    </ol>

    <!-- Actions rares, à droite (CONVENTIONS-IHM) : seulement pour une fiche ajoutée à la main -->
    <div v-if="personne.prospect_id !== null" class="btns rares">
      <AppBouton variante="secondaire" petit @click="emit('modifier')">Modifier</AppBouton>
      <AppBouton variante="danger" petit @click="emit('supprimer')">Supprimer…</AppBouton>
    </div>
  </div>
</template>

<style scoped>
.histo {
  display: flex;
  flex-direction: column;
  gap: 14px;
}
.btn :deep(.i) {
  width: 18px;
  height: 18px;
}
.nouvelle {
  display: flex;
  flex-direction: column;
  gap: 8px;
}
textarea {
  width: 100%;
  min-height: 64px;
  padding: 10px 12px;
  border: 1px solid var(--bord);
  border-radius: 12px;
  background: var(--surface);
  color: var(--texte);
  font: inherit;
  resize: vertical;
}
textarea:focus {
  outline: 2px solid var(--primaire);
  outline-offset: 1px;
}
.frise {
  list-style: none;
  margin: 0;
  padding: 0 0 0 6px;
  display: flex;
  flex-direction: column;
}
.frise li {
  position: relative;
  display: flex;
  gap: 14px;
  padding-bottom: 14px;
}
/* Le trait vertical qui relie les notes */
.frise li:not(:last-child)::before {
  content: '';
  position: absolute;
  left: 5px;
  top: 14px;
  bottom: 0;
  width: 2px;
  background: var(--bord);
}
.point {
  flex: none;
  width: 12px;
  height: 12px;
  margin-top: 4px;
  border-radius: 50%;
  background: var(--primaire);
  box-shadow: 0 0 0 3px var(--primaire-doux);
}
.contenu {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.texte {
  white-space: pre-line;
  overflow-wrap: anywhere;
}
.mini {
  display: flex;
  gap: 4px;
}
.mini button {
  min-height: 40px;
  padding: 0 10px;
  border: 0;
  border-radius: 8px;
  background: none;
  color: var(--texte-doux);
  font: inherit;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
}
.mini button:hover {
  background: var(--surface2);
  color: var(--texte);
}
.mini .rouge:hover {
  color: var(--erreur);
}
.rares {
  justify-content: flex-end;
  border-top: 1px solid var(--bord);
  padding-top: 12px;
}
</style>
