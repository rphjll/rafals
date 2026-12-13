<script setup lang="ts">
// Mes abonnés (demande de Raphael du 11/12/2026 : « quand je clic sur abonné je doit voir mes abonnés ») : ouverte en
// touchant « 12 abonnés » dans Mon profil. Le plus récent d'abord, « Marion D. · abonnée depuis le 03/12/2026 » ;
// un abonné qui est aussi prestataire a un lien vers sa page. Fiche : .doc/ihm/RM-ABONNEMENTS-IHM.md.
import AppSquelette from '../components/ui/AppSquelette.vue'
import { onMounted, ref } from 'vue'
import { appelerServeur, messageErreur } from '../api'
import AvatarPrestataire from '../components/prestataire/AvatarPrestataire.vue'
import AppAlerte from '../components/ui/AppAlerte.vue'
import AppIcone from '../components/ui/AppIcone.vue'
import AppVide from '../components/ui/AppVide.vue'
import { formaterDate } from '../outils/dates'

interface AbonneVisible {
  nom: string // « Marion D. »
  abonne_le: string
  prestataire_id: number | null // sa page publique, s'il est aussi prestataire
  a_une_photo: boolean
}

const abonnes = ref<AbonneVisible[] | null>(null)
const erreur = ref('')

onMounted(async () => {
  try {
    abonnes.value = await appelerServeur<AbonneVisible[]>('/api/moi/prestataire/abonnes')
  } catch (e) {
    erreur.value = messageErreur(e)
  }
})
</script>

<template>
  <div class="page">
    <RouterLink to="/profil" class="retour"><AppIcone nom="retour" />Mon profil</RouterLink>
    <div class="tete">
      <h1>Mes abonnés<template v-if="abonnes?.length"> · {{ abonnes.length }}</template></h1>
      <p>Les personnes qui vous suivent. Elles sont prévenues quand vous avez un créneau libre.</p>
    </div>
    <AppAlerte v-if="erreur">{{ erreur }}</AppAlerte>
    <div v-if="abonnes?.length" class="liste">
      <div v-for="(a, rang) in abonnes" :key="rang" class="ligne">
        <AvatarPrestataire :id="a.prestataire_id ?? 0" :nom="a.nom" :a-une-photo="a.a_une_photo" taille="mini" />
        <div class="txt">
          <b>{{ a.nom }}</b>
          <span>Abonné depuis le {{ formaterDate(a.abonne_le) }}<template v-if="a.prestataire_id"> · prestataire</template></span>
        </div>
        <span v-if="a.prestataire_id" class="fin">
          <RouterLink class="btn btn-2 btn-petit" :to="`/prestataires/${a.prestataire_id}`" :aria-label="`Voir ${a.nom}`"><AppIcone nom="suite" /></RouterLink>
        </span>
      </div>
    </div>
    <AppVide
      v-else-if="abonnes"
      titre="Pas d'abonné pour l'instant"
      texte="Vos clients peuvent vous suivre avec le bouton « S’abonner » de votre page."
      bouton="Retour à mon profil"
      vers="/profil"
    />
    <AppSquelette v-else-if="!erreur" forme="ligne" :nombre="4" etiquette="Chargement de vos abonnés" />
  </div>
</template>
