# rafals — Charte visuelle

## Depuis le 10/11/2026 : le style de la grande maquette, partout (lots 14.5 et 14.6)

Demande de Raphael : « exactement pareil que la maquette » (`.doc/ihm/maquette-site-complet.html`). Ce qui suit l'emporte sur les sections plus bas quand elles se contredisent.
- **Où** : les styles de la maquette sont recopiés tels quels dans `frontend/src/style.css`, bloc `@layer components` (une classe Tailwind posée en plus garde la priorité). Les écrans écrivent ces classes : `page`, `tete`, `section`, `section-titre`, `carte` (+ `p-[18px]`), `ligne` / `liste`, `ico-rond`, `puce p-ok|p-att|p-err|p-neutre|p-accent`, `btn btn-1|btn-2|btn-danger|btn-danger-2|btn-verrou|btn-accent` (+ `btn-petit`), `btns`, `chips`/`chip`, `stats`/`stat`, `tuiles`/`tuile`, `onglets`, `seg` (+ `seg-inline`), `switch`, `reglage`/`rl`/`exemple`, `bandeau b-ok|b-att|b-err|b-neutre|b-vert`, `champ`/`form`, `hero`, `presta`, `dmd`…, `pp-…` (page publique), `ig-…`/`bm`/`dep` (profil), `jcase`/`cal`/`legende`/`bulle-jour` (agenda), `voile`/`fenetre` (fenêtres), `toast` (message court). Les composants communs les posent déjà (`AppBouton`, `AppChamp`, `AppOnglets`, `AppSegment`, `AppBadge`, `AppAlerte`, `AppSection`, `AppFenetre`, `AppMessage`, `AppInterrupteur`).
- **Couleurs** : celles de la maquette, en clair et en sombre (fond `#F2F6F1`, texte `#16211A`, vert `#2F6B4F`, orange `#E0773A`…), plus 3 nouvelles : `--surface2` (fond des lignes et cadres doux), `--accent-doux` (orange pâle), `--hachure` (rouge des heures fermées de l'agenda). Les ronds des personnes : 10 couleurs pleines `--av1` à `--av10`, lettre blanche (`AppInitiales`, `couleurDe` dans `outils/noms.ts`).
- **Formes** : cartes 18 px de coin, fine bordure grise et ombre légère ; boutons 14 px (46 px de haut, 38 px en petit) ; champs 12 px (48 px de haut) ; colonne de page de 880 px (1100 px pour l'agenda et l'administration, 680 px pour le profil, la page publique et la connexion).
- **Icônes** : celles de la maquette, au trait (`AppIcone`, tracés dans `outils/icones.ts`). `AppPicto` reste pour les dossiers de métiers.
- **Compteur des messages** : pastille orange (avant : rouge).
- **Montants** : l'espace des milliers, « 37 500,00 € ».
- **« Mon agenda » n'a plus de style à part** : la classe `style-classique` est retirée (Raphael : « tu fais l'agenda pareil que la maquette »).


> Choisie par Raphael le 28/09/2026 en regardant la maquette cliquable `.doc/ihm/maquette-charte.html` (https://claude.ai/artifact/K2WSEd51fSMiCsQ2S3s3R7) : ambiance **B. Vert sauge**, boutons **arrondis**.
> Ces valeurs sont recopiées telles quelles dans les réglages de Tailwind au lot des écrans ; on ne tape jamais une couleur à la main dans un écran.

> **Style « chaleureux » depuis le 07/10/2026** (choisi par Raphael, « A », sur la maquette `.doc/ihm/maquette-trois-styles.html`, puis `.doc/ihm/maquette-style-chaleureux.html`, https://claude.ai/artifact/3GejTyBQFa9dZXbrmmChQc) : les couleurs ne changent pas ; les polices et les formes changent (voir « Polices » et « Formes »). **Exception : l'écran « Mon agenda » garde les formes d'avant** (Raphael, 04/10/2026 : « l'agenda ne dois pas changer »).

> **Grande maquette depuis le 10/11/2026** (lot 14.1, demande de Raphael : « change le style de mon site avec la maquette complete », `.doc/ihm/maquette-site-complet.html`) : les couleurs ne changent pas ; **polices** Bricolage Grotesque (titres) et Figtree (texte) à la place de Nunito ; **formes** : coins moyens (champs 12 px, cartes 18 px, boutons 14 px), fine bordure grise + ombre légère sur les cartes, bouton secondaire blanc à bordure grise ; **formes douces qui flottent** derrière les pages (`.deco`, `App.vue`) ; **en-tête** un peu transparent avec flou, petites icônes devant les entrées. Les tableaux « Polices » et « Formes » plus bas décrivent le style « chaleureux » d'avant, gardé pour l'historique. « Mon agenda » garde toujours son ancien style (sans les formes qui flottent).

## Couleurs

| Rôle | Nom technique | Mode clair | Mode sombre | Sert à |
|---|---|---|---|---|
| Fond de page | `fond` | `#F3F6F2` | `#121713` | Derrière tout |
| Surface | `surface` | `#FFFFFF` | `#1A211C` | Cartes, fenêtres, en-tête |
| Texte | `texte` | `#1D2620` | `#E7ECF2` | Texte principal |
| Texte secondaire | `texte-doux` | `#58665C` | `#A3AEBD` | Villes, dates, aides |
| Bordure | `bord` | `#D8E1DA` | `#2C3730` | Contours des cartes et des champs |
| **Couleur principale** | `primaire` | `#2F6B4F` (vert sauge) | `#79C49C` | Logo, bouton principal, prix, liens d'action |
| Texte sur couleur principale | `primaire-texte` | `#FFFFFF` | `#0F1A13` | Texte des boutons principaux |
| Principale très claire | `primaire-doux` | `#E2EEE7` | `#1C3024` | Survol, avatar, ligne sélectionnée |
| **Touche** | `accent` | `#D9793A` (orange) | `#F0955A` | Étoiles des avis, point du logo « rafals. », contour de focus clavier |

**Ajouté le 12/12/2026 (audit)** : l'orange vif se lisait mal en petit texte.
| Rôle | Nom technique | Clair | Sombre | Sert à |
|---|---|---|---|---|
| Orange des dessins | `--accent` | `#E0773A` | `#F0955A` | Points, barres, cadres ; jamais du texte |
| Orange du texte | `--accent-texte` | `#9C430F` | `#F5A673` | Mots en orange, ex. « Nouveau » |
| Orange plein | `--accent-fort` | `#B85413` | `#F0955A` | Bouton [Chercher], pastille de nombre, étoiles |

## Couleurs d'état (identiques quelle que soit l'ambiance)

| État | Texte clair / fond clair | Texte sombre / fond sombre | Exemples |
|---|---|---|---|
| OK | `#2E7D4F` / `#E3F2E8` | `#6CC592` / `#17301F` | « SIRET vérifié », « Rendez-vous confirmé » |
| En attente | `#B26A00` / `#FCF0DC` | `#F0B35A` / `#33260F` | « Sans SIRET », « Devis en attente » |
| Erreur / annulé | `#B3261E` / `#FBE4E2` | `#F08A82` / `#3A1A18` | « Rendez-vous annulé », message d'erreur |
| Neutre / interdit | `#8A94A3` sur `#E8ECF1` | `#6D7888` sur `#262E39` | Bouton verrouillé 🔒, « Espèces seulement » |

## Couleurs techniques (ajoutées au lot 0.4, 28/09/2026)
| Nom technique | Mode clair | Mode sombre | Sert à |
|---|---|---|---|
| `sur-etat` | `#FFFFFF` | `#0F1A13` | Texte posé sur une couleur d'état pleine (message court vert ou rouge) |
| `voile` | noir bleuté à 55 % | idem | Fond assombri derrière une fenêtre |

## Couleur du calendrier (ajoutée le 03/10/2026, demandée par Raphael : « un vert vif »)
| Nom technique | Mode clair | Mode sombre | Sert à |
|---|---|---|---|
| `ouvert` | `#5FD38A` | `#1F8A4A` | Fond d'un jour ouvert dans le calendrier de « Mon agenda » |
| `ouvert-texte` | `#0F2A1A` | `#F2FFF6` | Texte posé sur ce vert ; bord en pointillés d'une ouverture exceptionnelle |

## Couleurs de la nouvelle présentation (ajoutées le 04/10/2026, demandées par Raphael : « plus de couleurs »)
Le vert sauge et l'orange restent les deux couleurs de rafals ; ils sont seulement utilisés en plus grandes surfaces.
| Nom technique | Mode clair | Mode sombre | Sert à |
|---|---|---|---|
| `fonce` | `#1F4D38` | `#1C3024` | Fond du grand bandeau de l'accueil |
| `sur-fonce` / `sur-fonce-doux` | `#FFFFFF` / `#D5E6DC` | `#E7ECF2` / `#A3AEBD` | Titre / texte posés sur `fonce` |
| `fonce-vif` | `#5FD38A` | `#79C49C` | Mots mis en avant sur `fonce` (« près de chez vous. ») |
| `accent-vif` / `accent-vif-texte` | `#E8863F` / `#1D2620` | `#F0955A` / `#1D2620` | Bouton orange [Rechercher], bandeau « Vous proposez vos services ? » |
| `teinte-orange` (+ `-texte`) | `#FBE7D8` / `#7A3A0E` | `#3A2616` / `#F4B48A` | Tuiles des dossiers de métiers |
| `teinte-vert` (+ `-texte`) | `#D8ECDF` / `#1F4D38` | `#1C3024` / `#8FD5AE` | idem |
| `teinte-jaune` (+ `-texte`) | `#FBEBC6` / `#6E4300` | `#33290F` / `#EFCB73` | idem |
| `teinte-bleu` (+ `-texte`) | `#DCEAF7` / `#1D4A72` | `#17293A` / `#93C2EC` | idem |
| `teinte-rose` (+ `-texte`) | `#F8DFE4` / `#7F2238` | `#3A1B24` / `#F0A3B4` | idem |
| `teinte-violet` (+ `-texte`) | `#E8E1F6` / `#49317F` | `#271F3D` / `#C2ADF0` | idem |

## Couleurs de la carte de visite (ajoutées le 22/10/2026, lot 10.4)
| Nom technique | Mode clair | Mode sombre | Sert à |
|---|---|---|---|
| `papier` / `encre` / `encre-douce` | `#FFFFFF` / `#1D2620` / `#58665C` | les mêmes | Aperçu de « Ma carte de visite » : une carte imprimée reste blanche, même en mode sombre |

Toutes les couleurs sont écrites à un seul endroit : `frontend/src/style.css`.

## Polices (gratuites, installées dans rafals)
Installées avec l'application (paquets `@fontsource-variable`), jamais chargées depuis Google : charger une police chez Google envoie l'adresse du visiteur à Google sans son accord (RGPD).
- **Logo « La tuile »** (choisi par Raphael le 13/12/2026, n° 38 de `.doc/ihm/maquette-logos.html`, https://claude.ai/artifact/5tSsqyST5A1HWMJNSRH5Pu) : le « r » dans un carré vert aux coins ronds, puis « afals » en vert et le point orange. Toujours le composant `AppLogo` (lettres Bricolage Grotesque en tracés), jamais le mot tapé à la main. Clair : carré `primaire`, r blanc ; sombre : carré vert clair, r foncé. Icônes de l'application (`frontend/public/icone-*.png`) : le même « r » et le point orange sur fond vert.
- **Titres et texte** (depuis le 07/10/2026) : **Nunito**, graisse 500 pour le texte, 700 à 900 pour les titres (ex. « Bonjour Julie ! » en 900). Les deux fichiers de la police sont rangés dans `frontend/src/assets/polices/` (avec sa licence libre OFL) et déclarés en haut de `style.css` : le paquet n'a pas pu être installé par npm le 07/10/2026 (erreur de certificat dans le conteneur).
- Avant le 07/10/2026, et encore sur « Mon agenda » : titres en Bricolage Grotesque, texte en Figtree.
- Chiffres alignés (`tabular-nums`) pour les prix, les notes et les heures.

## Formes (style « chaleureux », 07/10/2026)
| Élément | Classe à écrire | Valeur | Avant (et encore sur « Mon agenda ») |
|---|---|---|---|
| Champs, petits cadres | `rounded-rafals` | 16 px | 10 px |
| Cartes, fenêtres | `carte` (coins, fond, ombre d'un coup) ou `rounded-carte` | 26 px, ombre douce, pas de bordure | 10 px, bordure grise, pas d'ombre |
| Boutons, liens du menu | `rounded-bouton` | complètement ronds | 10 px |
| Badges (étiquettes d'état) | — | bouts complètement ronds | pareil |

- **Une carte s'écrit `carte`**, jamais « `rounded-… border border-bord bg-surface` » à la main. Ex. `<article class="carte p-5">`. Les écrans pas encore repassés gardent leur bordure avec des coins de 16 px : à convertir au fur et à mesure.
- Ombre des cartes : `0 8px 28px` vert foncé à 10 % en clair, noir à 35 % en sombre (`--ombre-carte`).
- (Jusqu'au 10/11/2026, « Mon agenda » gardait l'ancien style par la classe `style-classique` : retirée, voir en haut.)
- **Rond d'une personne sans photo** : depuis le 10/11/2026, couleur pleine (`--av1` à `--av10`) et 1re lettre en blanc, toujours la même couleur pour un même nom (`AppInitiales`). Ex. « Marie D. » est toujours dans la même couleur, à l'accueil comme dans les messages.
- Pictogrammes des dossiers de métiers : `AppPicto` (tracés et teintes dans `frontend/src/outils/pictos.ts`). Dessin de la rue aux trois maisons : `frontend/src/assets/quartier.svg` (une image : ses couleurs sont dans le fichier).

## Boutons (un seul composant `AppBouton`, 5 variantes)
| Variante | Aspect | Exemple |
|---|---|---|
| Principal | Fond vert, texte blanc | « Réserver mardi 14/10 à 10 h 00 », « Rechercher » |
| Secondaire | Fond vert très clair (`primaire-doux`), texte vert, sans bordure (avant le 07/10/2026 : fond blanc, bordure verte) | « Demander un devis » |
| Danger | Fond rouge très clair (`erreur-doux`), texte rouge, sans bordure (avant : fond blanc, bordure rouge) | « Annuler », « Supprimer » |
| Verrouillé | Fond gris, texte gris, 🔒, bulle d'explication au clic | « 🔒 Payer par carte » chez Karim sans SIRET |
| Accent (04/10/2026) | Fond orange `accent-vif`, texte foncé | « Rechercher » sur le bandeau vert foncé de l'accueil |
Hauteur minimale 42 px (confortable au doigt).

## Chargement (11/12/2026, choix de Raphael : « B avec les points mais qui sautent un peu l'un après l'autre […] et du coup toujours D »)
Deux signes seulement, choisis sur la maquette https://claude.ai/artifact/JqHs8f7tk9yEPVPwS6nDn4 :
- **Les 3 points** (`AppChargement`) : vert, orange, vert, qui sautent l'un après l'autre. Trois tailles : `petit` (points de 6 px, dans un bouton ou une ligne, ex. « Recherche… » de [Me localiser]), `moyen` (8 px, dans une carte, ex. « Recherche des créneaux libres… »), `grand` (11 px, page entière, ex. la page d'un prestataire). Dans un bouton vert, les points prennent la couleur du texte (blancs).
- **Le squelette** (`AppSquelette`) : la forme grise de ce qui va s'afficher, avec un reflet qui passe, pour une liste ou des cartes. Formes `carte` (rond, 2 lignes, pastille : ex. les prestataires de « Trouver »), `ligne` (ex. Messages, Mes clients, Documents) et `bloc` (ex. les cases du tableau de bord de « Mon entreprise »).
- Bouton occupé (`AppBouton :occupe`) : ses mots s'effacent, les 3 petits points sautent à leur place, le bouton garde sa largeur.
- « Réduire les animations » demandé par l'appareil : les points clignotent sur place au lieu de sauter, le reflet du squelette s'arrête.
- On n'écrit plus « Chargement… » seul à l'écran.

## Icônes (12/12/2026)
- Une icône au trait (`AppIcone`, dessins dans `outils/icones.ts`), jamais un emoji : cadenas au lieu de 🔒, éclair au lieu de ⚡, agenda au lieu de 📅. Seules les étoiles ★ ☆ des notes restent des caractères.
- Dans une phrase : `class="i-t"` (taille du texte). Un lien de retour : `class="retour"` avec l'icône `retour`.
- Un état commence toujours par une majuscule (« Payé », « À répondre ») : `AppBadge` s'en occupe.

## Mode sombre
Chaque couleur a sa valeur sombre (tableau ci-dessus), écrite une seule fois dans `style.css`, sous `:root.sombre`.
Depuis le 17/10/2026, chacun choisit dans « Paramètres » (`RM-PARAMETRES-IHM.md`) : **Automatique** (comme l'appareil, choix de départ), **Clair** ou **Sombre**. Le choix est gardé dans l'appareil ; la classe `sombre` est posée sur la page par `index.html` au chargement puis par `composables/useTheme.ts`. Un écran n'écrit jamais `dark:` ni `prefers-color-scheme` : il utilise les noms de couleurs, qui changent tout seuls.
