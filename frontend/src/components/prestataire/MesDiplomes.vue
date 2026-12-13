<script setup lang="ts">
// « Mes diplômes » dans Mon profil, pour un prestataire sans SIRET (RM-METIERS-SANS-SIRET.md, 10/12/2026).
// Un métier par ligne : 🔒 [Ajouter mon diplôme] → photo ou PDF + case « J'atteste… » ; ✓ Diplôme ajouté [Retirer].
// rafals ne vérifie pas le diplôme : c'est le prestataire qui l'atteste. 3 signalements de clients le retirent.
// SIRET vérifié (choix C du 10/12/2026) : une seule case « J'ai le diplôme ou l'expérience qu'il faut pour faire mes métiers. »
import { onMounted, ref } from 'vue'
import { ErreurServeur } from '../../api'
import { useMessage } from '../../composables/useMessage'
import { ACCEPTE_DIPLOME, ajouterDiplome, cocherQualification, type MesDiplomes, type MetierADiplome, mesDiplomes, retirerDiplome } from '../../outils/diplomes'
import AppAlerte from '../ui/AppAlerte.vue'
import AppBouton from '../ui/AppBouton.vue'
import AppCase from '../ui/AppCase.vue'
import AppChampFichier from '../ui/AppChampFichier.vue'
import AppFenetre from '../ui/AppFenetre.vue'
import AppSection from '../ui/AppSection.vue'
import AppIcone from '../ui/AppIcone.vue'

const { afficherMessage } = useMessage()
const diplomes = ref<MesDiplomes | null>(null)
const ouvert = ref<MetierADiplome | null>(null)
const fichier = ref<File | null>(null)
const atteste = ref(false)
const erreur = ref('')
const occupe = ref(false)
const qualificationCochee = ref(false)

onMounted(async () => {
  diplomes.value = await mesDiplomes().catch(() => null)
})

function ouvrir(metier: MetierADiplome) {
  ouvert.value = metier
  fichier.value = null
  atteste.value = false
  erreur.value = ''
}

async function envoyer() {
  if (!ouvert.value) return
  if (!fichier.value) return void (erreur.value = 'Choisissez la photo ou le PDF de votre diplôme.')
  if (!atteste.value) return void (erreur.value = 'Cochez la case pour attester sur l\'honneur.')
  occupe.value = true
  try {
    diplomes.value = await ajouterDiplome(ouvert.value.metier_id, fichier.value)
    afficherMessage(`Diplôme ajouté : « ${ouvert.value.nom} » est ouvert`)
    ouvert.value = null
  } catch (e) {
    erreur.value = e instanceof ErreurServeur ? e.message : 'Envoi impossible, réessayez.'
  } finally {
    occupe.value = false
  }
}

async function validerQualification() {
  diplomes.value = await cocherQualification()
  afficherMessage('Merci, c\'est noté.')
}

async function retirer(metier: MetierADiplome) {
  if (metier.diplome_id === null) return
  diplomes.value = await retirerDiplome(metier.diplome_id)
  afficherMessage(`Diplôme retiré : « ${metier.nom} » est de nouveau sous cadenas`)
}
</script>

<template>
  <AppSection v-if="diplomes?.qualification_a_cocher" titre="Mes diplômes">
    <p class="text-[14px] text-texte-doux">Pour certains métiers, la loi demande un diplôme ou de l'expérience, même avec un SIRET.</p>
    <AppCase v-model="qualificationCochee" :texte="diplomes.qualification" />
    <div>
      <AppBouton :variante="qualificationCochee ? 'principal' : 'verrouille'" raison-verrou="Cochez d'abord la case." @click="validerQualification">
        Valider
      </AppBouton>
    </div>
  </AppSection>
  <AppSection v-else-if="diplomes && diplomes.metiers.length" titre="Mes diplômes">
    <p class="text-[14px] text-texte-doux">
      Sans SIRET, ces métiers demandent un diplôme. Ajoutez-le sur l'honneur : rafals ne le vérifie pas, vous en êtes
      responsable.
    </p>
    <ul class="flex flex-col gap-2">
      <li v-for="m in diplomes.metiers" :key="m.metier_id" class="flex flex-wrap items-center gap-3">
        <span class="grow font-semibold">
          <template v-if="m.diplome_id"><AppIcone nom="ok" class="i-t text-ok" /> {{ m.nom }}</template>
          <template v-else><AppIcone nom="cadenas" class="i-t" /> {{ m.nom }}</template>
        </span>
        <AppBouton v-if="m.diplome_id" petit variante="secondaire" @click="retirer(m)">Retirer</AppBouton>
        <AppBouton v-else-if="m.bloque" petit variante="verrouille"
          raison-verrou="Plusieurs clients ont signalé ce diplôme : il est retiré. Créez votre auto-entreprise pour exercer ce métier.">
          Ajouter mon diplôme
        </AppBouton>
        <AppBouton v-else petit @click="ouvrir(m)">Ajouter mon diplôme</AppBouton>
      </li>
    </ul>

    <AppFenetre :ouverte="!!ouvert" :titre="`Mon diplôme : ${ouvert?.nom ?? ''}`" @fermer="ouvert = null">
      <AppChampFichier v-model="fichier" etiquette="Photo ou PDF du diplôme" aide="PDF, JPG ou PNG, 5 Mo au plus" :accepte="ACCEPTE_DIPLOME" />
      <AppCase v-model="atteste" :texte="diplomes.attestation" />
      <AppAlerte v-if="erreur">{{ erreur }}</AppAlerte>
      <AppBouton pleine-largeur :occupe="occupe" @click="envoyer">Ajouter mon diplôme</AppBouton>
    </AppFenetre>
  </AppSection>
</template>
