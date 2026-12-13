<script setup lang="ts">
// Page du parent, ouverte par le lien du mail (11/12/2026, .doc/ihm/RM-AUTORISATION-PARENTALE-IHM.md). Pas besoin de
// compte : le lien suffit. Ex. Sophie Martin lit l'autorisation pour Noé (14 ans), écrit son nom, choisit « Mère »,
// coche la case et clique [Je donne mon accord].
import { computed, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { appelerServeur, messageErreur } from '../api'
import AppAlerte from '../components/ui/AppAlerte.vue'
import AppBouton from '../components/ui/AppBouton.vue'
import AppCarte from '../components/ui/AppCarte.vue'
import AppCase from '../components/ui/AppCase.vue'
import AppChamp from '../components/ui/AppChamp.vue'
import AppSegment from '../components/ui/AppSegment.vue'
import { formaterDate } from '../outils/dates'

interface Autorisation {
  prenom: string
  nom: string
  date_naissance: string | null
  age: number | null
}

const route = useRoute()
const jeton = String(route.query.jeton ?? '')
const enfant = ref<Autorisation | null>(null)
const erreurLien = ref('')
const nomParent = ref('')
const lien = ref<'pere' | 'mere' | 'tuteur' | ''>('')
const certifie = ref(false)
const erreur = ref('')
const envoi = ref(false)
const fini = ref<'accepte' | 'refuse' | null>(null)
const confirmerRefus = ref(false)
const LIENS = [
  { valeur: 'mere' as const, texte: 'Mère' },
  { valeur: 'pere' as const, texte: 'Père' },
  { valeur: 'tuteur' as const, texte: 'Tuteur légal' },
]
const qui = computed(() => (enfant.value ? `${enfant.value.prenom} ${enfant.value.nom}` : ''))

onMounted(async () => {
  try {
    enfant.value = await appelerServeur<Autorisation>(`/api/autorisation-parentale?jeton=${encodeURIComponent(jeton)}`)
  } catch (e) {
    erreurLien.value = messageErreur(e)
  }
})

async function repondre(accepte: boolean) {
  erreur.value = ''
  envoi.value = true
  try {
    const r = await appelerServeur<{ statut: 'accepte' | 'refuse' }>('/api/autorisation-parentale', {
      jeton,
      accepte,
      nom_parent: nomParent.value,
      lien_parent: lien.value || null,
      certifie: certifie.value,
    })
    fini.value = r.statut
  } catch (e) {
    erreur.value = messageErreur(e)
  } finally {
    envoi.value = false
  }
}
</script>

<template>
  <div class="page">
    <AppCarte v-if="erreurLien" titre="Autorisation parentale">
      <AppAlerte>{{ erreurLien }}</AppAlerte>
    </AppCarte>

    <AppCarte v-else-if="fini === 'accepte'" titre="Merci !">
      <AppAlerte etat="ok">Votre accord est enregistré : {{ enfant?.prenom }} peut maintenant utiliser rafals.</AppAlerte>
      <p class="text-texte-doux">Un e-mail de confirmation lui a été envoyé. Vous pouvez fermer cette page.</p>
    </AppCarte>

    <AppCarte v-else-if="fini === 'refuse'" titre="C'est noté">
      <p>Vous avez refusé : {{ enfant?.prenom }} ne pourra ni écrire, ni réserver sur rafals. Vous pouvez fermer cette page.</p>
    </AppCarte>

    <AppCarte v-else-if="enfant" titre="Autorisation parentale" :intro="`${qui} vous demande votre accord pour utiliser rafals.`">
      <div class="flex flex-col gap-2 rounded-[14px] p-4 text-[14px]" style="background: var(--accent-doux)">
        <p>
          <strong>{{ qui }}</strong
          ><template v-if="enfant.date_naissance">, né(e) le {{ formaterDate(enfant.date_naissance) }} ({{ enfant.age }} ans)</template>.
        </p>
        <p>rafals sert à trouver des prestataires près de chez soi (ménage, cours, jardinage…) et à prendre rendez-vous. Avec votre accord, votre enfant pourra :</p>
        <ul class="list-disc pl-5">
          <li>écrire aux prestataires avec des messages tout prêts ;</li>
          <li>réserver un service et le payer (en espèces ou par carte) ;</li>
          <li>dès 16 ans, proposer ses propres services.</li>
        </ul>
        <p class="text-texte-doux">Ses données sont gardées par rafals, en France. Vous pouvez demander la fermeture de son compte à tout moment.</p>
      </div>

      <AppChamp v-model="nomParent" etiquette="Votre prénom et votre nom" obligatoire aide="Ex. Sophie Martin" autocomplete="name" />
      <AppSegment v-model="lien" etiquette="Vous êtes" :options="LIENS" />
      <AppCase v-model="certifie" :texte="`Je suis le parent ou le tuteur légal de ${enfant.prenom} et je l'autorise à utiliser rafals.`" />
      <AppAlerte v-if="erreur">{{ erreur }}</AppAlerte>
      <AppBouton pleine-largeur :occupe="envoi" @click="repondre(true)">Je donne mon accord</AppBouton>

      <div v-if="!confirmerRefus" class="text-center">
        <button type="button" class="text-[14px] text-texte-doux underline" @click="confirmerRefus = true">Je refuse</button>
      </div>
      <div v-else class="flex flex-col gap-2">
        <p class="text-[14px]">Refuser ? {{ enfant.prenom }} pourra seulement regarder les prestataires.</p>
        <div class="flex gap-2">
          <AppBouton variante="secondaire" @click="confirmerRefus = false">Annuler</AppBouton>
          <AppBouton variante="secondaire" :occupe="envoi" @click="repondre(false)">Oui, je refuse</AppBouton>
        </div>
      </div>
    </AppCarte>
  </div>
</template>
