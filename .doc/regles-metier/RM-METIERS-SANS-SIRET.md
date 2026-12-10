# Règle métier — Métiers autorisés ou non sans SIRET

> Écrit par Claude le 09/10/2026, à la demande de Raphael (« non je ne veux pas m'ochuper de ca dans l'amin commande faut que ca soit automatique »). Complète `RM-PRESTATAIRES.md` § « Limites d'un prestataire sans SIRET », règle 1.
> **Construit le 12/10/2026** : rubrique `metier.siret_obligatoire` (`schema_v26.sql`), remplie d'après la liste `sans_siret` de `backend/app/donnees/metiers.json` (les 50 métiers autorisés, par leur code). ⚠️ **À montrer à un avocat avant la mise en ligne** : ce classement est fait par prudence, il ne vaut pas un avis juridique.

## Objectif
Dire, pour chacun des 129 métiers de rafals, si un prestataire **sans SIRET vérifié** peut répondre aux demandes de ce métier. Le site l'applique tout seul : aucun écran d'administration.
- Exemple 1 : Emma, sans SIRET, voit [Répondre] sur « Promener mon chien le midi » (Promeneur de chiens : autorisé).
- Exemple 2 : Karim, sans SIRET, ne voit pas [Répondre] sur « Fuite sous l'évier » (Plombier : SIRET obligatoire). Avec un SIRET vérifié, il répond à tout.

## Les trois groupes
| Groupe | Nombre | Ce que ça veut dire |
|---|---|---|
| **SIRET obligatoire, par la règle** | 56 | Le métier relève d'un des 11 mots validés par Raphael le 09/10/2026 (plomberie, électricité, gaz, bâtiment, coiffure, esthétique, réparation auto, santé, garde d'enfants de moins de 3 ans, transport de personnes, alimentation). |
| **SIRET obligatoire, ajouté par prudence** | 23 | Le métier n'est dans aucun des 11 mots, mais la loi y exige un diplôme, un certificat ou une inscription. Proposé par Claude, **gardé par Raphael le 09/10/2026 (« A »)**. |
| **Autorisé sans SIRET** | 50 | Petits services : dans les limites de prix, de nombre et de total par an. |

Un métier ajouté plus tard à la liste est « SIRET obligatoire » d'office, tant que ce fichier ne dit pas le contraire.

## Le classement, dossier par dossier

### Maison & travaux
- **SIRET obligatoire, par la règle** : Antenniste / Parabole (bâtiment) ; Carreleur (bâtiment) ; Chauffagiste (gaz) ; Climatisation / Pompe à chaleur (bâtiment) ; cordiste (bâtiment) ; Couvreur / Zingueur (bâtiment) ; Cuisiniste / Salles de bain (bâtiment) ; Domotique / Alarmes (électricité) ; Électricien (électricité) ; Façadier / Ravalement (bâtiment) ; Maçon (bâtiment) ; Menuisier / Ébéniste (bâtiment) ; Peintre en bâtiment (bâtiment) ; Pisciniste / Entretien piscine (bâtiment) ; Plaquiste (bâtiment) ; Plombier (plomberie) ; Poseur de sols / Parquet (bâtiment) ; Ramoneur (bâtiment) ; Serrurier (bâtiment) ; Stores / Volets (bâtiment) ; Vitrier (bâtiment).
- **SIRET obligatoire, par prudence** : Architecte d'intérieur / Décorateur (travaux dans un logement, assurance exigée dès qu'il dirige un chantier) ; Diagnostiqueur immobilier (certification obligatoire).
- **Autorisé sans SIRET** : Homme toutes mains / Multiservices, Montage de meubles.

### Ménage & entretien
- **SIRET obligatoire, par prudence** : Désinsectisation / Dératisation (produits dangereux, certificat obligatoire).
- **Autorisé sans SIRET** : Débarras / Vide-maison, Femme / Homme de ménage, Grand nettoyage / Fin de chantier, Nettoyage de canapés et tapis, Nettoyage de vitres, Repassage.

### Jardin & extérieur
- **SIRET obligatoire, par la règle** : Clôtures / Portails (bâtiment) ; Paysagiste (bâtiment) ; Terrassier (bâtiment).
- **SIRET obligatoire, par prudence** : Élagueur / Abattage (travail en hauteur, dangereux).
- **Autorisé sans SIRET** : Jardinier, Taille de haies.

### Beauté & bien-être
- **SIRET obligatoire, par la règle** : Barbier (coiffure) ; Coiffeur / Coiffeuse (coiffure ; « à domicile » fusionné dedans le 15/11/2026) ; Esthéticienne (esthétique) ; Extensions de cils / Regard (esthétique) ; Maquilleur / Maquilleuse (esthétique) ; Masseur / Masseuse bien-être (esthétique) ; Onglerie / Prothésiste ongulaire (esthétique) ; Sophrologue (santé).
- **SIRET obligatoire, par prudence** : Tatoueur / Pierceur (déclaration et formation à l'hygiène obligatoires).
- **Autorisé sans SIRET** : Conseil en image / Relooking.

### Santé
- **SIRET obligatoire, par la règle** : Diététicien / Nutritionniste (santé) ; Ergothérapeute (santé) ; Infirmier / Infirmière (santé) ; Kinésithérapeute (santé) ; Naturopathe / Médecines douces (santé) ; Orthophoniste (santé) ; Ostéopathe (santé) ; Pédicure-podologue (santé) ; Psychologue / Thérapeute (santé) ; Psychomotricien (santé) ; Sage-femme (santé).

### Enfants & famille
- **SIRET obligatoire, par la règle** : Assistante maternelle (garde d'enfants de moins de 3 ans).
- **Autorisé sans SIRET** : Aide aux devoirs, Animateur / Anniversaires enfants, Garde d'enfants / Baby-sitting.

### Cours & formation
- **SIRET obligatoire, par prudence** : Moniteur de conduite (autorisation d'enseigner obligatoire).
- **Autorisé sans SIRET** : Cours de couture, Cours de cuisine / Pâtisserie, Cours de dessin / Peinture, Cours de langues, Cours de musique, Cours d'informatique, Formateur / Consultant, Soutien scolaire.

### Sport & loisirs
- **SIRET obligatoire, par prudence** : Arts martiaux / Boxe (enseigner un sport contre de l'argent demande un diplôme) ; Coach sportif (enseigner un sport contre de l'argent demande un diplôme) ; Guide / Accompagnateur randonnée (enseigner un sport contre de l'argent demande un diplôme) ; Maître-nageur / Cours de natation (enseigner un sport contre de l'argent demande un diplôme) ; Moniteur d'équitation (enseigner un sport contre de l'argent demande un diplôme) ; Moniteur de surf / Sports nautiques (enseigner un sport contre de l'argent demande un diplôme) ; Professeur de danse (enseigner un sport contre de l'argent demande un diplôme) ; Professeur de tennis / Padel (enseigner un sport contre de l'argent demande un diplôme) ; Professeur de yoga / Pilates (le Pilates est un sport encadré ; le yoga seul ne l'est pas, rangé ici par prudence).

### Événements
- **SIRET obligatoire, par la règle** : Chef à domicile (alimentation) ; Pâtissier pour événements (alimentation) ; Traiteur (alimentation).
- **Autorisé sans SIRET** : Décorateur d'événements, DJ / Animation musicale, Fleuriste pour événements, Location matériel de fête / Photobooth, Magicien, Musicien / Chanteur, Organisateur de mariage / d'événements, Photographe, Vidéaste.

### Animaux
- **SIRET obligatoire, par la règle** : Vétérinaire (santé).
- **SIRET obligatoire, par prudence** : Éducateur canin (certificat obligatoire pour travailler avec des animaux) ; Maréchal-ferrant (métier d'artisan réglementé).
- **Autorisé sans SIRET** : Pet-sitter / Garde d'animaux, Promeneur de chiens, Toiletteur.

### Auto & transport
- **SIRET obligatoire, par la règle** : Carrossier (réparation auto) ; Chauffeur privé / VTC (transport de personnes) ; Contrôle technique (réparation auto) ; Dépannage / Remorquage (réparation auto) ; Mécanicien (réparation auto) ; Mécanicien à domicile (réparation auto) ; Mécanicien moto / Scooter (réparation auto).
- **SIRET obligatoire, par prudence** : Coursier / Livraison (transport de marchandises, inscription obligatoire avec un véhicule à moteur) ; Déménageur (transport de marchandises, inscription obligatoire) ; Réparation de vélos (réparation de véhicules, métier d'artisan).
- **Autorisé sans SIRET** : Lavage / Nettoyage auto.

### Numérique & bureau
- **SIRET obligatoire, par prudence** : Comptable / Aide à la gestion (tenir une comptabilité est réservé aux experts-comptables).
- **Autorisé sans SIRET** : Community manager, Création de sites web, Dépannage informatique, Graphiste, Rédacteur / Correcteur, Réparation de téléphones, Secrétariat / Assistance administrative, Traducteur.

### Services à la personne
- **SIRET obligatoire, par prudence** : Aide à domicile / Seniors (personnes fragiles, autorisation obligatoire).
- **Autorisé sans SIRET** : Conciergerie / Location saisonnière, Cordonnier / Clés, Courses et accompagnement, Couturière / Retouches, Écrivain public, Horloger, Réparation d'électroménager.

### Autre
- **SIRET obligatoire, par prudence** : Autre (métier inconnu : SIRET obligatoire d'office).

## Cas tranchés par Claude (à relire)
- **Garde d'enfants / Baby-sitting : autorisé.** La règle interdit la garde des moins de 3 ans, mais le métier ne dit pas l'âge de l'enfant ; c'est le petit service le plus courant. La carte de la demande et l'avertissement au client diront « enfants de 3 ans et plus seulement, sans SIRET ». L'âge n'est pas contrôlé par le site.
- **Homme toutes mains / Multiservices et Montage de meubles : autorisés**, bien qu'ils soient dans le dossier « Maison & travaux » : petits bricolages sans gros œuvre. Ex. poser une tringle, monter une armoire.
- **Jardinier et Taille de haies : autorisés** ; **Paysagiste, Terrassier, Clôtures / Portails : SIRET obligatoire** (ce sont des travaux).
- **Courses et accompagnement : autorisé** ; conduire une personne contre de l'argent reste interdit sans SIRET (transport de personnes).
- **Photographe, DJ, Musicien, Magicien, cours particuliers, dépannage informatique : autorisés.**

## Tous les métiers ouverts sans SIRET (construit le 10/12/2026, à vérifier)
Idée de Raphael (09-10/12/2026) : « un prestataire sans siret met plombier bah il a le droit […] sur sa fiche il y a écrit plombier (homme a toute main) et toujours la pastile non pro » ; « faut que ca soit cohérent pas genre coiffeur (homme toute main) ». Elle **remplace** l'ancien « métier à prendre à la place » du 25/11/2026 (liste `EQUIVALENTS_SANS_SIRET`, retirée).

Chaque métier a un **accès sans SIRET** (colonne `metier.acces_sans_siret`, rangé dans `backend/app/donnees/metiers.json` → `petits_travaux`) :

| Accès | Quels métiers | Ce que voit le client | Ce que peut faire le non-pro |
|---|---|---|---|
| `libre` | les 50 métiers « autorisés sans SIRET » (liste plus haut) | « Jardinier · Non pro » | tout, avec les limites de `RM-PRESTATAIRES.md` |
| `petits_travaux` | 29 métiers à SIRET où de petits travaux restent possibles | « Plombier (petits dépannages) · Non pro » | répond à toutes leurs demandes, mêmes limites (100 € par proposition, 2 000 € sur 12 mois) |
| `diplome` | tous les autres métiers à SIRET (santé, coiffure, esthétique, sport, conduite, gaz, toiture…) | « Coiffeur / Coiffeuse (diplômé) · Non pro » | 🔒 tant qu'il n'a pas ajouté son diplôme |

La parenthèse des « petits travaux » est propre à chaque métier (colonne `metier.precision_non_pro`) :
Plombier (petits dépannages) · Électricien (petits dépannages) · Peintre en bâtiment (petits travaux de peinture) · Plaquiste (petits travaux) · Carreleur (petits travaux) · Poseur de sols (petits travaux) · Stores / Volets (petits dépannages) · Clôtures (petits travaux) · Menuisier (petits travaux) · Cuisiniste (montage de meubles) · Paysagiste (entretien de jardin) · Élagueur (petite taille) · Déménageur (aide au déménagement) · Coursier (à pied ou à vélo) · Aide à domicile (courses et compagnie) · Éducateur canin (promenades et jeux) · Chef à domicile (cuisine maison) · Traiteur (plats maison) · Pâtissier pour événements (pâtisserie maison) · Maquilleur (conseils maquillage) · Comptable (aide administrative) · Architecte d'intérieur (conseils déco) · Antenniste (réglage d'antenne) · Pisciniste (entretien de piscine) · Vitrier (petites réparations) · Mécanicien (petit entretien) · Moto (petit entretien) · Réparation de vélos (petites réparations) · Autre (petits services).
Avec un SIRET vérifié, le nom seul s'affiche partout (« Plombier »).

### Le diplôme sur l'honneur (décision de Raphael du 10/12/2026 : choix B)
« c pas mon probleme si il y a un probleme et je n'ai pas a régler les problemes » : **rafals ne vérifie pas le diplôme**.
- Dans « Mon profil › Mes diplômes », chaque métier à diplôme de sa liste a une ligne : 🔒 Coiffeur / Coiffeuse [Ajouter mon diplôme].
- [Ajouter mon diplôme] : une photo ou un PDF (PDF, JPG ou PNG, 5 Mo au plus) et la case « J'atteste avoir ce diplôme. Un faux diplôme entraîne la fermeture de mon compte. » Le cadenas s'en va tout de suite.
- Il peut le retirer : le cadenas revient.
- Exemple 1 : Sarah, sans SIRET, coiffeuse, ajoute son CAP en photo le 10/12 → elle répond à « Coupe à domicile » ; sa fiche dit « Coiffeur / Coiffeuse (diplômé) · Non pro ».
- Exemple 2 : Karim, sans SIRET, choisit « Infirmier » sans diplôme → [Répondre] reste verrouillé : « « Infirmier / Infirmière » demande un diplôme : ajoutez-le dans « Mon profil › Mes diplômes » (sur l'honneur), ou créez votre auto-entreprise… ».

### Avec un SIRET : une seule case (choix C de Raphael du 10/12/2026)
Question de Raphael : « est ce que une auto entreprise doit aussi avoir un diplome ? » Oui : pour certains métiers (bâtiment, plomberie, électricité, mécanique, coiffure, esthétique, santé, VTC…), la loi demande un diplôme ou de l'expérience, quel que soit le statut. Le SIRET ne le prouve pas. Choix C, « la phrase doit etre simple et claire » :
- Un prestataire avec SIRET vérifié qui exerce au moins un métier qui demande un SIRET voit dans « Mon profil › Mes diplômes » la case **« J'ai le diplôme ou l'expérience qu'il faut pour faire mes métiers. »** et [Valider]. Une seule fois ; la date est gardée (`prestataire.qualification_attestee_le`, `schema_v55`).
- Pas de photo, pas de cadenas : rien n'est bloqué s'il ne la coche pas. rafals l'a dit, c'est à lui de respecter la loi.
- Exemple 1 : Karim, SIRET vérifié, électricien → la case s'affiche ; il coche, [Valider] → « Merci, c'est noté. », elle ne revient plus.
- Exemple 2 : Lucie, SIRET vérifié, seulement Jardinier et Repassage → pas de case.

### Signaler un faux diplôme (ajouté par Claude le 10/12/2026)
- Sur la fiche du prestataire, sous chaque métier « (diplômé) » : [Signaler un faux diplôme : …].
- Seul un client qui a eu un rendez-vous confirmé avec lui peut signaler, une seule fois.
- Au **3e client différent** (`DIPLOME_SIGNALEMENTS_POUR_RETIRER`), le diplôme est retiré tout seul, le prestataire est prévenu (notification + mail), et il ne peut plus le redéposer pour ce métier : il doit créer son auto-entreprise. Aucun travail pour l'administrateur.

### La case du client (10/12/2026)
Avant d'accepter une proposition ou de réserver un non-pro, le client coche : « J'ai compris que Emma Leroy n'est pas un professionnel : pas de facture, pas de garantie, pas d'assurance professionnelle. Je le choisis en connaissance de cause, et rafals n'est pas responsable de la prestation. » Sans la case, le serveur refuse (« Cochez la case… »). La date est gardée (`rendez_vous.risques_acceptes_le`).

### Qui peut faire quoi
| Action | Qui | Condition |
|---|---|---|
| Répondre à une demande d'un métier `libre` ou `petits_travaux` | Prestataire | Les limites de `RM-PRESTATAIRES.md` s'il n'a pas de SIRET vérifié |
| Répondre à une demande d'un métier `diplome` | Prestataire | SIRET vérifié, ou diplôme ajouté sur l'honneur |
| Ajouter ou retirer un diplôme | Prestataire sans SIRET vérifié | Le métier est dans sa liste ; pas retiré après 3 signalements |
| Cocher « J'ai le diplôme ou l'expérience qu'il faut… » | Prestataire avec SIRET vérifié | Au moins un métier qui demande un SIRET ; une fois |
| Signaler un faux diplôme | Client | Un rendez-vous confirmé avec ce prestataire ; une fois |
| Changer l'accès d'un métier | Claude, dans `metiers.json`, sur décision de Raphael | Pas d'écran d'administration |

Tests : `tests/test_particuliers.py` (accès lu dans la base pour chaque métier, nom montré, cadenas, diplôme, 3 signalements, case du client).

## Références
- `RM-PRESTATAIRES.md` (§ « Limites d'un prestataire sans SIRET »), `RM-DEMANDES.md`, `RM-METIERS.md`
- Base : `db/schema_v54.sql` (tables `diplome`, `signalement_diplome`), `db/schema_v55.sql` (case des professionnels)
