// Tableau comparatif de « Paramètres › Ma formule » (demande de Raphael du 08/12/2026 : « les comparatifs […] entre les
// forfaits ») ; règles : RM-PAIEMENTS.md § N15. Une ligne par fonction ; true = ✓, false = —, texte = écrit tel quel.

export interface LigneComparatif {
  texte: string
  gratuit: boolean | string
  premium: boolean | string
}

export const COMPARATIF: { titre: string; lignes: LigneComparatif[] }[] = [
  {
    titre: 'Le prix',
    lignes: [
      { texte: 'Abonnement', gratuit: '0 €', premium: '0 €' },
      { texte: 'Commission de rafals sur vos paiements par carte', gratuit: '0 %', premium: '5 %' },
    ],
  },
  {
    titre: 'Travailler',
    lignes: [
      { texte: 'Profil et page publique', gratuit: true, premium: true },
      { texte: 'Demandes des clients et propositions', gratuit: true, premium: true },
      { texte: 'Messages', gratuit: true, premium: true },
      { texte: 'Agenda et rendez-vous', gratuit: true, premium: true },
      { texte: 'Avis', gratuit: true, premium: true },
      { texte: '⚡ Réservation immédiate', gratuit: false, premium: true },
    ],
  },
  {
    titre: 'Argent',
    lignes: [
      { texte: 'Paiement par carte', gratuit: true, premium: true },
      { texte: 'Devis et factures automatiques', gratuit: true, premium: true },
      { texte: 'Encaissé dans l’année et barre de TVA', gratuit: false, premium: true },
    ],
  },
  {
    titre: 'Gérer et se faire connaître',
    lignes: [
      { texte: 'Mes clients', gratuit: false, premium: true },
      { texte: 'Carte de visite à imprimer', gratuit: false, premium: true },
      { texte: 'Être mis en avant', gratuit: false, premium: 'Bientôt' },
      { texte: 'Mon site', gratuit: false, premium: 'Bientôt' },
    ],
  },
  {
    titre: 'Démarches',
    lignes: [
      { texte: 'Guide de l’auto-entreprise', gratuit: true, premium: true },
      { texte: 'Créer mon auto-entreprise avec rafals', gratuit: false, premium: true },
      { texte: 'Déclarer à l’URSSAF', gratuit: false, premium: true },
    ],
  },
]
