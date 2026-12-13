<script setup lang="ts">
// Administration › Comptes (.doc/ihm/RM-ADMINISTRATION-IHM.md). Lot 19.17 : état « suspendu » et [Suspendre…] / [Lever].
import { onMounted, ref } from 'vue'
import { appelerServeur, messageErreur } from '../../api'
import { useCompte } from '../../composables/useCompte'
import { useMessage } from '../../composables/useMessage'
import AppAlerte from '../ui/AppAlerte.vue'
import AppBadge from '../ui/AppBadge.vue'
import AppBouton from '../ui/AppBouton.vue'
import AppFenetre from '../ui/AppFenetre.vue'
import FenetreTexte, { type DemandeTexte } from '../FenetreTexte.vue'

interface CompteAdministre {
  id: number
  email: string
  prenom: string
  nom: string
  email_verifie: boolean
  est_administrateur: boolean
  ferme: boolean
  suspension: 'verification' | 'confirmee' | null
  suspension_motif: string | null
}

const { chargerCompte } = useCompte()
const { afficherMessage } = useMessage()
const comptes = ref<CompteAdministre[]>([])
const erreur = ref('')

async function charger() {
  try {
    comptes.value = await appelerServeur<CompteAdministre[]>('/api/admin/comptes')
  } catch (e) {
    erreur.value = messageErreur(e)
  }
}
onMounted(charger)

// Suspension décidée par l'administrateur (lot 19.17, RM-IA.md § 2.1) : motif envoyé à la personne
const aSuspendre = ref<DemandeTexte | null>(null)
const suspendre = (c: CompteAdministre): DemandeTexte => ({
  titre: `Suspendre ${c.prenom} ${c.nom} ?`,
  explication: "La personne garde l'accès à son compte, mais ne peut plus écrire, réserver ni publier. Un prestataire disparaît des recherches et ses rendez-vous à venir sont annulés. Le motif lui est envoyé par e-mail.",
  etiquette: 'Motif', aide: 'ex. « Insultes répétées envers des prestataires »', chemin: `/api/admin/comptes/${c.id}/suspendre`, cle: 'motif',
  bouton: 'Suspendre', danger: true, reussite: `${c.prenom} ${c.nom} est suspendu.`,
})
async function lever(c: CompteAdministre) {
  try {
    await appelerServeur(`/api/admin/suspensions/${c.id}/lever`, {})
    afficherMessage(`${c.prenom} ${c.nom} peut de nouveau tout faire. Un e-mail l'a prévenu.`)
    await charger()
  } catch (e) {
    afficherMessage(messageErreur(e), 'erreur')
  }
}

const cible = ref<CompteAdministre | null>(null)
const erreurFenetre = ref('')

function ouvrir(compte: CompteAdministre) {
  cible.value = compte
  erreurFenetre.value = ''
}

async function changerRole() {
  const compte = cible.value
  if (!compte) return
  const nommer = !compte.est_administrateur
  try {
    await appelerServeur(`/api/admin/comptes/${compte.id}/administrateur`, { est_administrateur: nommer })
    cible.value = null
    afficherMessage(`${compte.prenom} ${compte.nom} ${nommer ? 'est administrateur' : "n'est plus administrateur"}.`)
    await chargerCompte() // si l'on s'est retiré son propre rôle, le menu change
    await charger()
  } catch (e) {
    erreurFenetre.value = messageErreur(e)
  }
}
</script>

<template>
  <div class="flex flex-col gap-3">
    <AppAlerte v-if="erreur">{{ erreur }}</AppAlerte>
    <div class="overflow-x-auto carte">
      <table class="w-full min-w-[640px] border-collapse text-sm">
        <thead>
          <tr class="text-left text-xs tracking-wide text-texte-doux uppercase">
            <th class="border-b border-bord px-3 py-2.5">Nom</th>
            <th class="border-b border-bord px-3 py-2.5">Adresse e-mail</th>
            <th class="border-b border-bord px-3 py-2.5">Adresse</th>
            <th class="border-b border-bord px-3 py-2.5">Rôle</th>
            <th class="border-b border-bord px-3 py-2.5"></th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="ligne in comptes" :key="ligne.id" class="border-b border-bord last:border-0">
            <td class="px-3 py-2.5">{{ ligne.nom }} {{ ligne.prenom }}</td>
            <td class="px-3 py-2.5">{{ ligne.email }}</td>
            <td class="px-3 py-2.5">
              <AppBadge :etat="ligne.email_verifie ? 'ok' : 'attente'">{{ ligne.email_verifie ? 'vérifiée' : 'non vérifiée' }}</AppBadge>
            </td>
            <td class="px-3 py-2.5">
              <AppBadge v-if="ligne.ferme" etat="neutre">fermé</AppBadge>
              <AppBadge v-else-if="ligne.est_administrateur" etat="ok">administrateur</AppBadge>
              <AppBadge v-if="ligne.suspension" etat="erreur" :title="ligne.suspension_motif ?? ''" class="ml-1">
                {{ ligne.suspension === 'verification' ? 'à vérifier' : 'suspendu' }}
              </AppBadge>
            </td>
            <td class="flex flex-wrap justify-end gap-2 px-3 py-2.5">
              <template v-if="!ligne.ferme && !ligne.est_administrateur">
                <AppBouton v-if="ligne.suspension" variante="secondaire" @click="lever(ligne)">Lever la suspension</AppBouton>
                <AppBouton v-else variante="danger" @click="aSuspendre = suspendre(ligne)">Suspendre…</AppBouton>
              </template>
              <AppBouton
                v-if="!ligne.ferme"
                :variante="ligne.est_administrateur ? 'danger' : 'secondaire'"
                @click="ouvrir(ligne)"
              >
                {{ ligne.est_administrateur ? 'Retirer le rôle' : 'Nommer administrateur' }}
              </AppBouton>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <AppFenetre
      :ouverte="cible !== null"
      :titre="
        cible?.est_administrateur
          ? `Retirer le rôle d'administrateur à ${cible?.prenom} ${cible?.nom} ?`
          : `Nommer ${cible?.prenom} ${cible?.nom} administrateur ?`
      "
      @fermer="cible = null"
    >
      <div class="flex flex-col gap-3">
        <p v-if="cible?.est_administrateur">Il ou elle garde son compte, sans l'écran Administration.</p>
        <p v-else>Tous les droits : voir tous les comptes, vérifier les accords, nommer d'autres administrateurs.</p>
        <AppAlerte v-if="erreurFenetre">{{ erreurFenetre }}</AppAlerte>
      </div>
      <template #pied>
        <AppBouton :variante="cible?.est_administrateur ? 'danger' : 'principal'" @click="changerRole">
          {{ cible?.est_administrateur ? 'Retirer' : 'Nommer' }}
        </AppBouton>
        <AppBouton variante="secondaire" @click="cible = null">Annuler</AppBouton>
      </template>
    </AppFenetre>
    <FenetreTexte :demande="aSuspendre" @fermer="aSuspendre = null" @fait="(aSuspendre = null), charger()" />
  </div>
</template>
